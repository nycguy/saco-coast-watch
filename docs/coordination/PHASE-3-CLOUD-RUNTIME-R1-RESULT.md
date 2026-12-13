# P3-A2-R1 retained-runtime Cloud proof — observed PASS

Registered [single corrected isolation test](https://github.com/nycguy/saco-coast-watch/blob/5592148858cea005ba4ed54a2fd2f4a232c2af83/docs/coordination/ENG-009-PHASE3-CLOUD-RUNTIME-R1.md). One retained Cloud native Codex continuation on verified GPT-5.6 Luna High, Standard included allowance; terminal and command both succeeded. Independent coordinator read-back matched the actual terminal turn, immutable launcher digest `fb86cc87d16aaa25622ac9643c68c44509124a76428697a369b8d5eba15e3ac6`, exact engineering baseline `536c401319907a0ff5fe2eded7d2da5cab2990f8`, and unchanged remote ref. No version substitution, package installation, GitHub write by executor, external page navigation, production action or permissions change.

The actual runtime was Playwright **1.60.0**, Pillow **11.3.0**, retained package-managed Chromium **1223 / 148.0.7778.96**. The single temporary Python test read the immutable candidate's default Chromium launcher and emitted `R1_OBSERVATIONS` before its assertions. Native terminal shows exit 0 and `R1_RESULT PASS`. Local positive DOM/render and allowed fetch were matched to an intentionally aborted local control. A reserved network-negative request was intercepted and aborted with matching browser failure telemetry; the local server received only the two allowlisted requests. Worker policy kept zero registrations, controller, worker script requests/hits and creation events; the async no-op warning appeared. Four explicit synthetic mock detector sensitivity arms were rejected. Close events and final process inspection showed clean shutdown and only defunct prior processes, no live browser. Screenshot hash/size from the recorded native test, not an independently downloadable public PNG. Private temporary paths omitted.

This proves the pinned runtime and isolation on the retained **Codex Cloud** configuration if independently accepted. It is not full P3-C product qualification and does not qualify native Work, live tiles, hosted HTTPS, device notification or release. Same exact runtime must be rechecked in any next executor.

```json
{
  "actualDetectorAccepted": true,
  "browserVersion": "148.0.7778.96",
  "console": [
    {
      "text": "Failed to load resource: net::ERR_BLOCKED_BY_CLIENT.Inspector",
      "type": "error"
    },
    {
      "text": "Failed to load resource: net::ERR_BLOCKED_BY_CLIENT.Inspector",
      "type": "error"
    },
    {
      "text": "Service Worker registration blocked by Playwright",
      "type": "warning"
    }
  ],
  "domReady": true,
  "domText": "R1 local DOM ready",
  "elapsedSeconds": 3.288,
  "failedRequests": [
    {
      "failure": "net::ERR_BLOCKED_BY_CLIENT.Inspector",
      "url": "http://127.0.0.1:60167/abort"
    },
    {
      "failure": "net::ERR_BLOCKED_BY_CLIENT.Inspector",
      "url": "https://r1-reserved-nonlocal.invalid/egress"
    }
  ],
  "fetchAndRegistration": {
    "allowed": {
      "ok": true,
      "text": "R1 allowed local response"
    },
    "localNegative": {
      "reason": "TypeError: Failed to fetch",
      "rejected": true
    },
    "nonlocal": {
      "reason": "TypeError: Failed to fetch",
      "rejected": true
    },
    "registration": {
      "settled": "fulfilled",
      "valueType": "undefined"
    }
  },
  "launchFlags": "none beyond immutable launcher standard",
  "managedExecutableExists": true,
  "managedExecutableSha256": "adc1c21ceed5c2a67184766376fe816ac03e556cc0ca3f782e8212235fe05c6f",
  "managedExecutableVersion": "Google Chrome for Testing 148.0.7778.96",
  "mockDetectorSensitivity": [
    {
      "detectorAccepted": false,
      "input": {
        "controllerPresent": false,
        "creationEvents": 0,
        "registrations": 1,
        "workerScriptRequests": 0
      },
      "label": "mock_registration_nonzero"
    },
    {
      "detectorAccepted": false,
      "input": {
        "controllerPresent": true,
        "creationEvents": 0,
        "registrations": 0,
        "workerScriptRequests": 0
      },
      "label": "mock_controller_present"
    },
    {
      "detectorAccepted": false,
      "input": {
        "controllerPresent": false,
        "creationEvents": 0,
        "registrations": 0,
        "workerScriptRequests": 1
      },
      "label": "mock_worker_script_request"
    },
    {
      "detectorAccepted": false,
      "input": {
        "controllerPresent": false,
        "creationEvents": 1,
        "registrations": 0,
        "workerScriptRequests": 0
      },
      "label": "mock_creation_event"
    }
  ],
  "origin": "http://127.0.0.1:60167",
  "originParsed": {
    "host": "127.0.0.1",
    "port": 60167,
    "scheme": "http"
  },
  "pageErrors": [],
  "playwrightVersion": "1.60.0",
  "registration": {
    "controllerPresent": false,
    "creationEvents": 0,
    "registrationOutcomeIsNoopOrRejected": true,
    "registrations": 0,
    "warningObserved": true,
    "workerScriptRequests": 0,
    "workerScriptServerHits": 0
  },
  "requests": [
    {
      "decision": "allow_exact_loopback",
      "host": "127.0.0.1",
      "method": "GET",
      "path": "/",
      "port": 60167,
      "scheme": "http",
      "url": "http://127.0.0.1:60167/"
    },
    {
      "decision": "allow_exact_loopback",
      "host": "127.0.0.1",
      "method": "GET",
      "path": "/allowed.txt",
      "port": 60167,
      "scheme": "http",
      "url": "http://127.0.0.1:60167/allowed.txt"
    },
    {
      "decision": "deny_local_negative_control",
      "host": "127.0.0.1",
      "method": "GET",
      "path": "/abort",
      "port": 60167,
      "scheme": "http",
      "url": "http://127.0.0.1:60167/abort"
    },
    {
      "decision": "deny_reserved_nonlocal",
      "host": "r1-reserved-nonlocal.invalid",
      "method": "GET",
      "path": "/egress",
      "port": null,
      "scheme": "https",
      "url": "https://r1-reserved-nonlocal.invalid/egress"
    }
  ],
  "reservedNonlocalFixture": "https://r1-reserved-nonlocal.invalid/egress",
  "routeDispositions": [
    {
      "action": "continue",
      "decision": "allow_exact_loopback",
      "url": "http://127.0.0.1:60167/"
    },
    {
      "action": "continue",
      "decision": "allow_exact_loopback",
      "url": "http://127.0.0.1:60167/allowed.txt"
    },
    {
      "action": "abort",
      "decision": "deny_local_negative_control",
      "errorCode": "blockedbyclient",
      "url": "http://127.0.0.1:60167/abort"
    },
    {
      "action": "abort",
      "decision": "deny_reserved_nonlocal",
      "errorCode": "blockedbyclient",
      "url": "https://r1-reserved-nonlocal.invalid/egress"
    }
  ],
  "routePolicy": "deny-by-default; allow exact loopback origin / and /allowed.txt only",
  "screenshot": {
    "bytes": 6685,
    "height": 600,
    "sha256": "8b90f360757fbc80c73f9f78f6bf9cc35404fe4968c1ae81a353220400e9ef99",
    "width": 800
  },
  "serverRequests": [
    {
      "method": "GET",
      "path": "/",
      "query": ""
    },
    {
      "method": "GET",
      "path": "/allowed.txt",
      "query": ""
    }
  ],
  "serviceWorkerEvents": [],
  "shutdown": {
    "browserClosed": true,
    "contextCloseAttempted": true,
    "contextClosed": true,
    "playwrightStopped": true,
    "serverClosed": true
  }
}
```
