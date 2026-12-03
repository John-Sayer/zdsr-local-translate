using System;
using System.Diagnostics;
using System.IO;
using System.Net;
using System.Text;

namespace LocalAddinCommon
{
    /// <summary>
    /// Talks to the local translation service on 127.0.0.1:26610 and starts it
    /// when it is not running. The service directory is read from service_root.txt
    /// next to this DLL; if that file is missing, the DLL directory is used.
    /// </summary>
    static class LocalService
    {
        const string BaseUrl = "http://127.0.0.1:26610";
        static readonly object startLock = new object();

        static string ServiceRoot()
        {
            try
            {
                string dir = Path.GetDirectoryName(typeof(LocalService).Assembly.Location);
                string f = Path.Combine(dir, "service_root.txt");
                if (File.Exists(f))
                {
                    string s = File.ReadAllText(f, Encoding.UTF8).Trim();
                    if (s.Length > 0) return s;
                }
                return dir;
            }
            catch { return "."; }
        }

        public static bool Healthy()
        {
            for (int i = 0; i < 3; i++)  // a single reset should not count as "service down"
                if (HealthyOnce()) return true;
            return false;
        }

        static bool HealthyOnce()
        {
            try
            {
                var req = (HttpWebRequest)WebRequest.Create(BaseUrl + "/health");
                req.Proxy = null;  // never use a system proxy for localhost
                req.Timeout = 1000;
                using (var resp = (HttpWebResponse)req.GetResponse())
                    return resp.StatusCode == HttpStatusCode.OK;
            }
            catch { return false; }
        }

        /// <summary>Starts the service with start.vbs when it is not running.</summary>
        public static bool EnsureRunning(int waitSeconds)
        {
            if (Healthy()) return true;
            lock (startLock)
            {
                if (Healthy()) return true;
                try
                {
                    string vbs = Path.Combine(ServiceRoot(), "start.vbs");
                    if (!File.Exists(vbs)) return false;
                    Process.Start(new ProcessStartInfo("wscript.exe", "\"" + vbs + "\"")
                    {
                        UseShellExecute = false,
                        CreateNoWindow = true,
                    });
                }
                catch { return false; }
                for (int i = 0; i < waitSeconds * 4; i++)
                {
                    System.Threading.Thread.Sleep(250);
                    if (Healthy()) return true;
                }
                return false;
            }
        }

        /// <summary>Retries when the local connection is reset before a response arrives.</summary>
        public static string Post(string pathAndQuery, byte[] body, string contentType, int timeoutMs)
        {
            for (int i = 0; ; i++)
            {
                try { return PostOnce(pathAndQuery, body, contentType, timeoutMs); }
                catch (WebException e) when (e.Response == null && e.Status != WebExceptionStatus.Timeout && i < 2) { }
            }
        }

        static string PostOnce(string pathAndQuery, byte[] body, string contentType, int timeoutMs)
        {
            var req = (HttpWebRequest)WebRequest.Create(BaseUrl + pathAndQuery);
            req.Proxy = null;
            req.Method = "POST";
            req.ContentType = contentType;
            req.Timeout = timeoutMs;
            req.ReadWriteTimeout = timeoutMs;
            req.ContentLength = body.Length;
            using (var s = req.GetRequestStream()) s.Write(body, 0, body.Length);
            try
            {
                using (var resp = (HttpWebResponse)req.GetResponse())
                using (var r = new StreamReader(resp.GetResponseStream(), Encoding.UTF8))
                    return r.ReadToEnd();
            }
            catch (WebException e) when (e.Response != null)
            {
                using (var r = new StreamReader(e.Response.GetResponseStream(), Encoding.UTF8))
                    throw new Exception(r.ReadToEnd());
            }
        }
    }
}
