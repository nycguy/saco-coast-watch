import importlib.util, pathlib, tempfile, unittest
from unittest.mock import patch
from types import SimpleNamespace

ROOT=pathlib.Path(__file__).resolve().parents[1]
P=ROOT/'scripts'/'fetch_webcam_snapshots.py'
S=importlib.util.spec_from_file_location('fetch_webcam_snapshots',P)
w=importlib.util.module_from_spec(S); S.loader.exec_module(w)

class WebcamSnapshotTests(unittest.TestCase):
 def jpeg(self):
  return b'\xff\xd8'+b'x'*5000+b'\xff\xd9'
 def test_jpeg_validation(self):
  self.assertTrue(w.looks_like_jpeg(self.jpeg()))
  self.assertFalse(w.looks_like_jpeg(b'not-a-jpeg'))
 def test_capture_frame_uses_actual_stream(self):
  with tempfile.TemporaryDirectory() as td:
   dest=pathlib.Path(td)/'frame.jpg'
   def runner(cmd,**_kwargs):
    self.assertIn('https://example.test/live.m3u8',cmd)
    pathlib.Path(cmd[-1]).write_bytes(self.jpeg())
    return SimpleNamespace(returncode=0,stderr=b'')
   used=w.capture_frame('https://example.test/live.m3u8',dest,runner=runner,which=lambda _name:'/usr/bin/ffmpeg')
   self.assertEqual(used,'https://example.test/live.m3u8')
   self.assertTrue(w.looks_like_jpeg(dest.read_bytes()))
 def test_capture_frame_retries_same_source_and_removes_partial_output(self):
  with tempfile.TemporaryDirectory() as td:
   dest=pathlib.Path(td)/'frame.jpg'
   calls=[]
   def runner(cmd,**_kwargs):
    calls.append(cmd[cmd.index('-i')+1])
    if len(calls)==1:
     dest.write_bytes(b'partial')
     return SimpleNamespace(returncode=1,stderr=b'segment rollover')
    dest.write_bytes(self.jpeg())
    return SimpleNamespace(returncode=0,stderr=b'')
   used=w.capture_frame('https://example.test/live.m3u8',dest,runner=runner,which=lambda _name:'/usr/bin/ffmpeg',retries=1)
   self.assertEqual(used,'https://example.test/live.m3u8')
   self.assertEqual(calls,['https://example.test/live.m3u8','https://example.test/live.m3u8'])
   self.assertTrue(w.looks_like_jpeg(dest.read_bytes()))
 def test_abellona_is_live_embed_not_static_thumbnail(self):
  with tempfile.TemporaryDirectory() as td:
   d=w.build(td)
   cam=d['cameras']['abellona']
   self.assertEqual(cam['status'],'live_embed')
   self.assertIsNone(cam['image'])
   self.assertIn('actual muted live player',cam['note'])
   self.assertFalse((pathlib.Path(td)/'abellona.jpg').exists())
 def test_markup_autoplays_muted_abellona_live_player(self):
  html=(ROOT/'index.html').read_text(encoding='utf-8')
  player=(ROOT/'js'/'abellona-player.mjs').read_text(encoding='utf-8')
  self.assertIn('id="abellonaPlayer" class="abellona-youtube-player"',html)
  self.assertIn('<meta name="referrer" content="strict-origin-when-cross-origin">',html)
  self.assertIn('id="abellonaWatchLive" type="button" hidden>Watch Live</button>',html)
  self.assertRegex(html,r'src="js/abellona-player\.mjs(?:\?v=[^"]+)?"')
  self.assertIn("ABELLONA_VIDEO_ID = 'HSQpqIWLViI'",player)
  self.assertIn('autoplay=1&amp;mute=1&amp;playsinline=1&amp;rel=0&amp;enablejsapi=1',html)
  self.assertIn('new yt.Player(iframe',player)
  self.assertIn('onStateChange: onPlayerState',player)
  self.assertIn('onAutoplayBlocked',player)
  self.assertIn('if (state === PLAYING)',player)
  self.assertIn('player.mute();',player)
  self.assertIn('player.playVideo();',player)
  self.assertNotIn('Autoplay did not start.',player)
  self.assertNotIn('fallbackMs',player)
  self.assertNotIn('id="abellonaPreviewImage"',html)
  self.assertIn('data-src="https://www.youtube.com/embed/HSQpqIWLViI?autoplay=1',html)
  iframe=html.split('id="abellonaPlayer"',1)[1].split('>',1)[0]
  self.assertNotIn(' src=',iframe)
 def test_markup_autoplays_muted_ferry_live_player(self):
  html=(ROOT/'index.html').read_text(encoding='utf-8')
  webcams=(ROOT/'js'/'webcams.js').read_text(encoding='utf-8')
  self.assertIn('id="ferryVideo" controls autoplay playsinline muted preload="auto"',html)
  self.assertNotIn('id="ferryStart"',html)
  self.assertIn('connectFerryLive();',webcams)
  self.assertIn('application/vnd.apple.mpegurl',webcams)
  self.assertIn('id="ferryArchiveRange"',html)
  self.assertIn('id="ferryReturnLive"',html)
  self.assertIn('loadFerryArchive();',webcams)
  self.assertIn('data/webcams/ferry-history/index.json',webcams)
 def test_preview_bytes_travel_inside_the_checksummed_feed(self):
  import base64
  with tempfile.TemporaryDirectory() as td:
   dest=pathlib.Path(td)/'frame.jpg'
   entry=w.camera_entry('Test','Source','https://example.test/live','data/webcams/test.jpg',dest,lambda path:path.write_bytes(self.jpeg()),'2026-12-10T01:00:00Z')
   self.assertEqual(entry['status'],'ok')
   self.assertEqual(base64.b64decode(entry['image'].split(',',1)[1]),self.jpeg())
   self.assertEqual(dest.read_bytes(),self.jpeg())
 def test_camera_entry_marks_source_unavailable_without_fake_image(self):
  with tempfile.TemporaryDirectory() as td:
   dest=pathlib.Path(td)/'failed.jpg'
   def fail(_path):
    raise RuntimeError('offline')
   entry=w.camera_entry('Test','Source','https://example.test/live','data/webcams/test.jpg',dest,fail,'2026-09-27T13:00:00Z')
   self.assertEqual(entry['status'],'unavailable')
   self.assertIsNone(entry['image'])
   self.assertIsNone(entry['fetched_at'])
   self.assertFalse(dest.exists())
 def test_build_marks_missing_ffmpeg_unavailable_without_blocking_publication(self):
  with tempfile.TemporaryDirectory() as td, patch.object(w, 'capture_ferry', side_effect=RuntimeError('ffmpeg is not available')):
   document=w.build(td)
   ferry=document['cameras']['ferry_beach']
   self.assertEqual(ferry['status'],'unavailable')
   self.assertIsNone(ferry['image'])
   self.assertIsNone(ferry['fetched_at'])
   self.assertIn('ffmpeg is not available',ferry['error'])
   self.assertTrue((pathlib.Path(td)/'webcams.json').is_file())

if __name__=='__main__':
 unittest.main()
