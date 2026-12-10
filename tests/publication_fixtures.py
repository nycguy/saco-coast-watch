"""Make mocked browser feeds one checksummed publication, just like production."""
def install(page, archive=False):
    page.route('https://api.github.com/repos/nycguy/saco-coast-watch/git/ref/heads/data-delivery*',lambda route:route.fulfill(status=503,body='{}'))
    page.route('**/data-delivery/current/publication.json*',lambda route:route.fulfill(status=503,body='{}'))
    script = '''(() => {
      const original=window.fetch.bind(window);
      window.fetch=async(input, options)=>{
        const url=new URL(typeof input==='string'?input:input.url,location.href);
        const response=await original(input,options);
        if(!url.pathname.endsWith('/data/manifest.json')||!response.ok)return response;
        const manifest=await response.json();
        const root=new URL('../',url);
        for(const [path,meta] of Object.entries(manifest.datasets)){
          const r=await original(new URL(path,root),{cache:'no-store'});
          if(!r.ok)continue;
          const bytes=await r.arrayBuffer();
          const digest=await crypto.subtle.digest('SHA-256',bytes);
          meta.sha256=Array.from(new Uint8Array(digest),b=>b.toString(16).padStart(2,'0')).join('');
        }
        if(__PIN_ARCHIVE__){
          const r=await original(new URL('data/webcams/ferry-history/index.json',root),{cache:'no-store'});
          if(r.ok){
            const digest=await crypto.subtle.digest('SHA-256',await r.arrayBuffer());
            manifest.history_archive={revision:'b'.repeat(40),sha256:Array.from(new Uint8Array(digest),b=>b.toString(16).padStart(2,'0')).join('')};
          }
        }
        return new Response(JSON.stringify(manifest),{status:200,headers:{'Content-Type':'application/json'}});
      };
    })();'''
    page.add_init_script(script.replace('__PIN_ARCHIVE__','true' if archive else 'false'))
