import urllib.request, time

paths = ['/train/', '/predict/']
for p in paths:
    url = 'http://127.0.0.1:8000' + p
    for i in range(10):
        try:
            r = urllib.request.urlopen(url, timeout=5)
            print(p, r.getcode())
            break
        except Exception as e:
            print('retry', p, i, str(e))
            time.sleep(1)
    else:
        print(p, 'failed')
