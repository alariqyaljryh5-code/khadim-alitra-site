// خادم العترة — نسخة الآيفون: غلاف WKWebView للنسخة الكاملة من التطبيق، مع إشعارات الأذان المحلية.
import UIKit
import WebKit
import AuthenticationServices
import Speech
import AVFoundation
import UserNotifications
import AVFoundation
import Photos

let APP_URL = URL(string: "https://alariqyaljryh5-code.github.io/khadim-alitra-site/app/?ios=1")!
let APP_HOST = "alariqyaljryh5-code.github.io"

@main
class AppDelegate: UIResponder, UIApplicationDelegate, UNUserNotificationCenterDelegate {
    var window: UIWindow?
    static var mask: UIInterfaceOrientationMask = .allButUpsideDown

    func application(_ application: UIApplication, supportedInterfaceOrientationsFor window: UIWindow?) -> UIInterfaceOrientationMask { AppDelegate.mask }

    func application(_ application: UIApplication, didFinishLaunchingWithOptions launchOptions: [UIApplication.LaunchOptionsKey: Any]?) -> Bool {
        try? AVAudioSession.sharedInstance().setCategory(.playback, mode: .default, options: [])
        UNUserNotificationCenter.current().delegate = self
        let w = UIWindow(frame: UIScreen.main.bounds)
        w.rootViewController = WebVC()
        w.makeKeyAndVisible()
        window = w
        application.shortcutItems = [
            UIApplicationShortcutItem(type: "#x-qibla", localizedTitle: "القبلة", localizedSubtitle: nil, icon: UIApplicationShortcutIcon(systemImageName: "location.north.line"), userInfo: nil),
            UIApplicationShortcutItem(type: "#x-misbaha", localizedTitle: "المسبحة", localizedSubtitle: nil, icon: UIApplicationShortcutIcon(systemImageName: "circle.dotted"), userInfo: nil),
            UIApplicationShortcutItem(type: "#quran", localizedTitle: "القرآن الكريم", localizedSubtitle: nil, icon: UIApplicationShortcutIcon(systemImageName: "book"), userInfo: nil),
            UIApplicationShortcutItem(type: "#x-jarida", localizedTitle: "جريدة اليوم", localizedSubtitle: nil, icon: UIApplicationShortcutIcon(systemImageName: "newspaper"), userInfo: nil)
        ]
        if let sc = launchOptions?[.shortcutItem] as? UIApplicationShortcutItem {
            DispatchQueue.main.asyncAfter(deadline: .now() + 2.5) { self.go(sc.type) }
            return false
        }
        return true
    }

    // الأوامر السريعة عند الضغط المطوّل على أيقونة التطبيق
    func application(_ application: UIApplication, performActionFor shortcutItem: UIApplicationShortcutItem, completionHandler: @escaping (Bool) -> Void) {
        go(shortcutItem.type)
        completionHandler(true)
    }

    func go(_ hash: String) {
        guard hash.hasPrefix("#"), hash.count < 40, hash.allSatisfy({ $0.isLetter || $0.isNumber || $0 == "#" || $0 == "-" }),
              let vc = window?.rootViewController as? WebVC else { return }
        DispatchQueue.main.asyncAfter(deadline: .now() + (vc.web.isLoading ? 2.5 : 0.2)) { vc.web.evaluateJavaScript("location.hash='\(hash)'", completionHandler: nil) }
    }

    // عرض الإشعار مع صوته حتى لو كان التطبيق مفتوحاً
    func userNotificationCenter(_ center: UNUserNotificationCenter, willPresent notification: UNNotification,
                                withCompletionHandler completionHandler: @escaping (UNNotificationPresentationOptions) -> Void) {
        completionHandler([.banner, .sound, .list])
    }

    func userNotificationCenter(_ center: UNUserNotificationCenter, didReceive response: UNNotificationResponse, withCompletionHandler completionHandler: @escaping () -> Void) {
        let info = response.notification.request.content.userInfo
        if let id = info["alm"] as? String {
            WebVC.cancelAlarm(id)
            if let vc = window?.rootViewController as? WebVC {
                DispatchQueue.main.asyncAfter(deadline: .now() + (vc.web.isLoading ? 2.5 : 0.3)) { vc.almTap(id) }
            }
        } else if let go = info["go"] as? String, go.hasPrefix("#"), go.count < 40, go.allSatisfy({ $0.isLetter || $0.isNumber || $0 == "#" || $0 == "-" }) {
            if let vc = window?.rootViewController as? WebVC {
                DispatchQueue.main.asyncAfter(deadline: .now() + (vc.web.isLoading ? 2.5 : 0.3)) { vc.web.evaluateJavaScript("location.hash='\(go)'", completionHandler: nil) }
            }
        }
        completionHandler()
    }
}

final class WebVC: UIViewController, WKNavigationDelegate, WKUIDelegate, WKScriptMessageHandler, ASWebAuthenticationPresentationContextProviding {
    var web: WKWebView!
    var authSession: ASWebAuthenticationSession?
    func presentationAnchor(for session: ASWebAuthenticationSession) -> ASPresentationAnchor { view.window ?? ASPresentationAnchor() }

    // التعرّف على الكلام بالعربية (للتلاوة والإدخال الصوتي): يستمع حتى يسكت المتكلّم ثانيتين أو ٢٠ ثانية كحدّ أقصى
    let voiceEngine = AVAudioEngine()
    var voiceTask: SFSpeechRecognitionTask?
    var voiceReq: SFSpeechAudioBufferRecognitionRequest?
    var voiceTimer: Timer?
    func voiceDone(_ id: String, _ text: String) {
        voiceTimer?.invalidate(); voiceTimer = nil
        if voiceEngine.isRunning { voiceEngine.stop(); voiceEngine.inputNode.removeTap(onBus: 0) }
        voiceReq?.endAudio(); voiceTask?.cancel(); voiceTask = nil; voiceReq = nil
        let j = (try? JSONSerialization.data(withJSONObject: [id, text], options: [])).flatMap { String(data: $0, encoding: .utf8) } ?? "[\"\",\"\"]"
        web.evaluateJavaScript("(function(a){window.__kaVoice&&window.__kaVoice(a[0],a[1])})(\(j))")
    }
    func startVoice(id: String) {
        SFSpeechRecognizer.requestAuthorization { st in
            DispatchQueue.main.async {
                guard st == .authorized, let rec = SFSpeechRecognizer(locale: Locale(identifier: "ar-SA")), rec.isAvailable else { self.voiceDone(id, ""); return }
                AVAudioSession.sharedInstance().requestRecordPermission { ok in
                    DispatchQueue.main.async {
                        guard ok else { self.voiceDone(id, ""); return }
                        do {
                            let ses = AVAudioSession.sharedInstance()
                            try ses.setCategory(.record, mode: .measurement, options: .duckOthers)
                            try ses.setActive(true, options: .notifyOthersOnDeactivation)
                            let req = SFSpeechAudioBufferRecognitionRequest(); req.shouldReportPartialResults = true
                            self.voiceReq = req
                            let node = self.voiceEngine.inputNode
                            node.installTap(onBus: 0, bufferSize: 1024, format: node.outputFormat(forBus: 0)) { b, _ in req.append(b) }
                            self.voiceEngine.prepare(); try self.voiceEngine.start()
                            var last = ""
                            let reset = {
                                self.voiceTimer?.invalidate()
                                self.voiceTimer = Timer.scheduledTimer(withTimeInterval: 2.2, repeats: false) { _ in self.voiceDone(id, last) }
                            }
                            reset()
                            DispatchQueue.main.asyncAfter(deadline: .now() + 20) { if self.voiceReq === req { self.voiceDone(id, last) } }
                            self.voiceTask = rec.recognitionTask(with: req) { r, e in
                                DispatchQueue.main.async {
                                    if let r = r { last = r.bestTranscription.formattedString; if r.isFinal { self.voiceDone(id, last); return }; reset() }
                                    if e != nil && self.voiceReq === req { self.voiceDone(id, last) }
                                }
                            }
                        } catch { self.voiceDone(id, "") }
                    }
                }
            }
        }
    }
    var offline: UIView?

    static let bg = UIColor { t in
        t.userInterfaceStyle == .dark ? UIColor(red: 6/255, green: 19/255, blue: 15/255, alpha: 1)
                                      : UIColor(red: 251/255, green: 248/255, blue: 241/255, alpha: 1)
    }

    override func viewDidLoad() {
        super.viewDidLoad()
        view.backgroundColor = WebVC.bg
        let cfg = WKWebViewConfiguration()
        if #available(iOS 14.0, *) { cfg.limitsNavigationsToAppBoundDomains = true }
        cfg.allowsInlineMediaPlayback = true
        cfg.mediaTypesRequiringUserActionForPlayback = []
        cfg.websiteDataStore = .default()
        let ucc = WKUserContentController()
        ucc.add(self, name: "kaios")
        let js = "window.KAIOS={v:'1',post:function(m){try{window.webkit.messageHandlers.kaios.postMessage(m)}catch(e){}}};"
        ucc.addUserScript(WKUserScript(source: js, injectionTime: .atDocumentStart, forMainFrameOnly: true))
        cfg.userContentController = ucc
        cfg.applicationNameForUserAgent = "KhadimAlitraIOS/1"

        web = WKWebView(frame: .zero, configuration: cfg)
        web.navigationDelegate = self
        web.uiDelegate = self
        web.isOpaque = false
        web.backgroundColor = WebVC.bg
        web.scrollView.backgroundColor = WebVC.bg
        web.allowsBackForwardNavigationGestures = true
        if #available(iOS 16.4, *) { web.isInspectable = false }
        web.translatesAutoresizingMaskIntoConstraints = false
        view.addSubview(web)
        NSLayoutConstraint.activate([
            web.leadingAnchor.constraint(equalTo: view.leadingAnchor),
            web.trailingAnchor.constraint(equalTo: view.trailingAnchor),
            web.topAnchor.constraint(equalTo: view.safeAreaLayoutGuide.topAnchor),
            web.bottomAnchor.constraint(equalTo: view.safeAreaLayoutGuide.bottomAnchor),
        ])
        web.load(URLRequest(url: APP_URL))
    }

    // ---------- التنقل: ما خرج عن التطبيق يُفتح في Safari ----------
    func webView(_ webView: WKWebView, decidePolicyFor navigationAction: WKNavigationAction,
                 decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
        guard let url = navigationAction.request.url else { return decisionHandler(.cancel) }
        let s = url.scheme?.lowercased() ?? ""
        if s == "about" || s == "blob" || s == "data" { return decisionHandler(.allow) }
        if (s == "https" || s == "http") && url.host == APP_HOST && url.path.contains("/khadim-alitra-site/app") {
            return decisionHandler(.allow)
        }
        UIApplication.shared.open(url)
        decisionHandler(.cancel)
    }

    func webView(_ webView: WKWebView, createWebViewWith configuration: WKWebViewConfiguration,
                 for navigationAction: WKNavigationAction, windowFeatures: WKWindowFeatures) -> WKWebView? {
        if let url = navigationAction.request.url { UIApplication.shared.open(url) }
        return nil
    }

    @available(iOS 15.0, *)
    func webView(_ webView: WKWebView, requestMediaCapturePermissionFor origin: WKSecurityOrigin,
                 initiatedByFrame frame: WKFrameInfo, type: WKMediaCaptureType,
                 decisionHandler: @escaping (WKPermissionDecision) -> Void) {
        decisionHandler(origin.host == APP_HOST ? .grant : .deny)
    }

    func webView(_ webView: WKWebView, runJavaScriptAlertPanelWithMessage message: String,
                 initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping () -> Void) {
        let a = UIAlertController(title: nil, message: message, preferredStyle: .alert)
        a.addAction(UIAlertAction(title: "حسناً", style: .default) { _ in completionHandler() })
        present(a, animated: true)
    }

    func webView(_ webView: WKWebView, runJavaScriptConfirmPanelWithMessage message: String,
                 initiatedByFrame frame: WKFrameInfo, completionHandler: @escaping (Bool) -> Void) {
        let a = UIAlertController(title: nil, message: message, preferredStyle: .alert)
        a.addAction(UIAlertAction(title: "إلغاء", style: .cancel) { _ in completionHandler(false) })
        a.addAction(UIAlertAction(title: "نعم", style: .default) { _ in completionHandler(true) })
        present(a, animated: true)
    }

    // ---------- أول تشغيل بلا إنترنت ----------
    func webView(_ webView: WKWebView, didFailProvisionalNavigation navigation: WKNavigation!, withError error: Error) { showOffline() }
    func webView(_ webView: WKWebView, didFinish navigation: WKNavigation!) { offline?.removeFromSuperview(); offline = nil }
    func webViewWebContentProcessDidTerminate(_ webView: WKWebView) { webView.reload() }

    func showOffline() {
        guard offline == nil else { return }
        let v = UIView(); v.backgroundColor = WebVC.bg; v.translatesAutoresizingMaskIntoConstraints = false
        let l = UILabel(); l.numberOfLines = 0; l.textAlignment = .center
        l.text = "خادم العترة\n\nيحتاج التطبيق اتصالاً بالإنترنت في أول تشغيل فقط،\nثم يعمل بعدها بلا إنترنت."
        l.font = .systemFont(ofSize: 17); l.textColor = .label
        let b = UIButton(type: .system); b.setTitle("إعادة المحاولة", for: .normal)
        b.titleLabel?.font = .boldSystemFont(ofSize: 18)
        b.addTarget(self, action: #selector(retry), for: .touchUpInside)
        let st = UIStackView(arrangedSubviews: [l, b]); st.axis = .vertical; st.spacing = 18
        st.translatesAutoresizingMaskIntoConstraints = false
        v.addSubview(st); view.addSubview(v)
        NSLayoutConstraint.activate([
            v.leadingAnchor.constraint(equalTo: view.leadingAnchor), v.trailingAnchor.constraint(equalTo: view.trailingAnchor),
            v.topAnchor.constraint(equalTo: view.topAnchor), v.bottomAnchor.constraint(equalTo: view.bottomAnchor),
            st.centerXAnchor.constraint(equalTo: v.centerXAnchor), st.centerYAnchor.constraint(equalTo: v.centerYAnchor),
            st.leadingAnchor.constraint(greaterThanOrEqualTo: v.leadingAnchor, constant: 24),
        ])
        offline = v
    }
    override var supportedInterfaceOrientations: UIInterfaceOrientationMask { AppDelegate.mask }

    /// المشغّل الموسّع: تدوير الشاشة للعرض، ثم إعادتها للطول عند التصغير
    func orient(_ land: Bool) {
        AppDelegate.mask = land ? .landscape : .allButUpsideDown
        if #available(iOS 16.0, *) {
            setNeedsUpdateOfSupportedInterfaceOrientations()
            view.window?.windowScene?.requestGeometryUpdate(.iOS(interfaceOrientations: land ? .landscapeRight : .portrait)) { _ in }
        } else {
            UIDevice.current.setValue((land ? UIInterfaceOrientation.landscapeRight : UIInterfaceOrientation.portrait).rawValue, forKey: "orientation")
            UIViewController.attemptRotationToDeviceOrientation()
        }
    }

    @objc func retry() { offline?.removeFromSuperview(); offline = nil; web.load(URLRequest(url: APP_URL)) }

    // ---------- الجسر مع صفحة التطبيق ----------
    func userContentController(_ userContentController: WKUserContentController, didReceive message: WKScriptMessage) {
        guard let m = message.body as? [String: Any], let t = m["t"] as? String else { return }
        switch t {
        case "schedule": schedule(m)
        case "alarms": alarms(m)
        case "orient": orient((m["v"] as? String) == "land")
        case "keepOn": UIApplication.shared.isIdleTimerDisabled = (m["on"] as? Bool) ?? false
        case "dailyNote": dailyNote(m)
        case "alarmCancel": if let id = m["id"] as? String { WebVC.cancelAlarm(id) }
        case "share":
            if let s = m["text"] as? String {
                let a = UIActivityViewController(activityItems: [s], applicationActivities: nil)
                a.popoverPresentationController?.sourceView = view
                present(a, animated: true)
            }
        case "saveImage":
            if let b = m["b64"] as? String, let d = Data(base64Encoded: b), let img = UIImage(data: d) {
                PHPhotoLibrary.requestAuthorization(for: .addOnly) { st in
                    guard st == .authorized || st == .limited else { return }
                    UIImageWriteToSavedPhotosAlbum(img, nil, nil, nil)
                    DispatchQueue.main.async { self.web.evaluateJavaScript("window.__kaSaved&&__kaSaved()") }
                }
            }
        case "voice":
            let id = (m["id"] as? String) ?? ""
            startVoice(id: id)
        case "auth":
            guard let us = m["url"] as? String, us.hasPrefix("https://openrouter.ai/"), let u = URL(string: us) else { break }
            let ses = ASWebAuthenticationSession(url: u, callbackURLScheme: "khadimalitra") { cb, _ in
                guard let cb = cb, let c = URLComponents(url: cb, resolvingAgainstBaseURL: false) else { return }
                let code = c.queryItems?.first(where: { $0.name == "code" })?.value ?? ""
                let st = c.queryItems?.first(where: { $0.name == "state" })?.value ?? ""
                let ok = code.range(of: "^[A-Za-z0-9._~-]{4,400}$", options: .regularExpression) != nil && st.range(of: "^[A-Za-z0-9_-]{0,100}$", options: .regularExpression) != nil
                if ok { DispatchQueue.main.async { self.web.evaluateJavaScript("window.__kaAuth&&window.__kaAuth('\(code)','\(st)')") } }
            }
            ses.presentationContextProvider = self
            ses.prefersEphemeralWebBrowserSession = false
            authSession = ses
            ses.start()
        case "http":
            let id = (m["id"] as? String) ?? ""
            guard let us = m["url"] as? String, us.hasPrefix("https://"), let u = URL(string: us) else { break }
            var rq = URLRequest(url: u, timeoutInterval: 90)
            rq.httpMethod = (m["method"] as? String) == "POST" ? "POST" : "GET"
            rq.setValue("Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1", forHTTPHeaderField: "User-Agent")
            rq.setValue("ar,en;q=0.8", forHTTPHeaderField: "Accept-Language")
            if let h = m["headers"] as? [String: String] { for (k, v) in h { rq.setValue(v, forHTTPHeaderField: k) } }
            if let b = m["body"] as? String { rq.httpBody = b.data(using: .utf8) }
            URLSession.shared.dataTask(with: rq) { d, r, _ in
                let st = (r as? HTTPURLResponse)?.statusCode ?? 0
                let data = (d ?? Data()).prefix(3_000_000)
                let txt = String(data: data, encoding: .utf8) ?? String(decoding: data, as: UTF8.self)
                let q = { (x: String) -> String in
                    let j = try? JSONSerialization.data(withJSONObject: [x], options: [])
                    let s = j.flatMap { String(data: $0, encoding: .utf8) } ?? "[\"\"]"
                    return String(s.dropFirst().dropLast())
                }
                DispatchQueue.main.async { self.web.evaluateJavaScript("window.__kaHttp&&window.__kaHttp(\(q(id)),\(st),\(q(txt)))") }
            }.resume()
        case "shareFile":
            if let b = m["b64"] as? String, let d = Data(base64Encoded: b) {
                let name = ((m["name"] as? String) ?? "file").replacingOccurrences(of: "/", with: "-")
                let u = FileManager.default.temporaryDirectory.appendingPathComponent(name)
                if (try? d.write(to: u)) != nil {
                    let a = UIActivityViewController(activityItems: [u], applicationActivities: nil)
                    a.popoverPresentationController?.sourceView = view
                    present(a, animated: true)
                }
            }
        case "open":
            if let s = m["url"] as? String, let u = URL(string: s) { UIApplication.shared.open(u) }
        default: break
        }
    }

    /// يجدول إشعارات الأذان القادمة (يسمح iOS بـ٦٤ إشعاراً معلّقاً، فنجدول أقرب ٦٠).
    func schedule(_ m: [String: Any]) {
        let plan = (m["plan"] as? [[Any]]) ?? []
        let on = (m["on"] as? Bool) ?? true
        let c = UNUserNotificationCenter.current()
        c.requestAuthorization(options: [.alert, .sound, .badge]) { ok, _ in
            c.getPendingNotificationRequests { reqs in
                c.removePendingNotificationRequests(withIdentifiers: reqs.map { $0.identifier }.filter { $0.hasPrefix("adhan-") })
                guard ok else { return }
                let now = Date().timeIntervalSince1970
                var n = 0
                for p in plan {
                    guard n < 40, p.count >= 2, let ms = (p[0] as? NSNumber)?.doubleValue, let name = p[1] as? String else { continue }
                    let at = ms / 1000
                    if at <= now + 5 { continue }
                    let ct = UNMutableNotificationContent()
                    ct.title = "حان وقت صلاة \(name)"
                    ct.body = "الله أكبر — حيّ على الصلاة"
                    ct.sound = on ? UNNotificationSound(named: UNNotificationSoundName("adhan.caf")) : .default
                    let comps = Calendar.current.dateComponents([.year, .month, .day, .hour, .minute], from: Date(timeIntervalSince1970: at))
                    let req = UNNotificationRequest(identifier: "adhan-\(Int(at))", content: ct,
                                                    trigger: UNCalendarNotificationTrigger(dateMatching: comps, repeats: false))
                    c.add(req, withCompletionHandler: nil)
                    n += 1
                }
            }
        }
    }
    /// المنبّه في الآيفون: سلسلة إشعارات كل نصف دقيقة يعلو صوتها حتى يُفتح التطبيق، والتشغيل المجدول إشعار يبدأ التلاوة عند الضغط.
    func alarms(_ m: [String: Any]) {
        let plan = (m["plan"] as? [[Any]]) ?? []
        let c = UNUserNotificationCenter.current()
        c.requestAuthorization(options: [.alert, .sound, .badge]) { ok, _ in
            c.getPendingNotificationRequests { reqs in
                c.removePendingNotificationRequests(withIdentifiers: reqs.map { $0.identifier }.filter { $0.hasPrefix("alm-") })
                guard ok else { return }
                let now = Date().timeIntervalSince1970
                var budget = 22
                for p in plan {
                    guard budget > 0, p.count >= 5, let ms = (p[0] as? NSNumber)?.doubleValue, let id = p[1] as? String,
                          let kind = p[2] as? String, let title = p[3] as? String else { continue }
                    let cfg = (p[4] as? [String: Any]) ?? [:]
                    let at = ms / 1000
                    if at <= now + 5 { continue }
                    if kind == "play" {
                        let ct = UNMutableNotificationContent()
                        ct.title = "حان وقت: \(title)"
                        ct.body = "اضغط للاستماع" + ((cfg["sub"] as? String).map { $0.isEmpty ? "" : " · \($0)" } ?? "")
                        ct.sound = .default
                        ct.userInfo = ["alm": id, "kind": kind]
                        if #available(iOS 15.0, *) { ct.interruptionLevel = .timeSensitive }
                        c.add(UNNotificationRequest(identifier: "alm-\(id)-\(Int(at))", content: ct, trigger: WebVC.trig(at)), withCompletionHandler: nil)
                        budget -= 1
                        continue
                    }
                    let snd = (cfg["sound"] as? String) ?? "chimes"
                    let ramp = (cfg["ramp"] as? NSNumber)?.intValue ?? 60
                    let steps = min(budget, 5)
                    for i in 0..<steps {
                        let ct = UNMutableNotificationContent()
                        ct.title = i == 0 ? title : "\(title) ⏰"
                        ct.body = ((cfg["msg"] as? String).flatMap { $0.isEmpty ? nil : $0 }) ?? "اضغط لإيقاف المنبّه"
                        let file = snd == "adhan" ? "adhan.caf" : "alm_\(snd)_\(i == 0 && ramp > 0 ? 1 : 2).caf"
                        ct.sound = UNNotificationSound(named: UNNotificationSoundName(file))
                        ct.threadIdentifier = "alm-\(id)"
                        ct.userInfo = ["alm": id, "kind": kind]
                        if #available(iOS 15.0, *) { ct.interruptionLevel = .timeSensitive }
                        c.add(UNNotificationRequest(identifier: "alm-\(id)-\(Int(at))-\(i)", content: ct, trigger: WebVC.trig(at + Double(i) * 30)), withCompletionHandler: nil)
                    }
                    budget -= steps
                }
            }
        }
    }

    /// حديث اليوم من الجريدة: إشعارات للأيام الخمسة القادمة، تتجدّد كلما فُتح التطبيق.
    func dailyNote(_ m: [String: Any]) {
        let on = (m["on"] as? Bool) ?? false
        let items = (m["items"] as? [[Any]]) ?? []
        let c = UNUserNotificationCenter.current()
        c.getPendingNotificationRequests { reqs in
            c.removePendingNotificationRequests(withIdentifiers: reqs.map { $0.identifier }.filter { $0.hasPrefix("dn-") })
            guard on else { return }
            c.requestAuthorization(options: [.alert, .sound]) { ok, _ in
                guard ok else { return }
                let now = Date().timeIntervalSince1970
                var n = 0
                for it in items {
                    guard n < 16, it.count >= 3, let at = (it[0] as? NSNumber)?.doubleValue, let title = it[1] as? String, let body = it[2] as? String, at > now + 30 else { continue }
                    let ct = UNMutableNotificationContent()
                    ct.title = title
                    ct.body = body
                    ct.sound = .default
                    ct.userInfo = ["go": (it.count > 3 ? (it[3] as? String) : nil) ?? "#x-jarida"]
                    c.add(UNNotificationRequest(identifier: "dn-\(Int(at))-\(n)", content: ct, trigger: WebVC.trig(at)), withCompletionHandler: nil)
                    n += 1
                }
            }
        }
    }

    static func trig(_ at: Double) -> UNCalendarNotificationTrigger {
        let comps = Calendar.current.dateComponents([.year, .month, .day, .hour, .minute, .second], from: Date(timeIntervalSince1970: at))
        return UNCalendarNotificationTrigger(dateMatching: comps, repeats: false)
    }

    /// يوقف بقية سلسلة المنبّه (حين يُفتح التطبيق أو يُضغط الإشعار).
    static func cancelAlarm(_ id: String) {
        let c = UNUserNotificationCenter.current(), pre = "alm-\(id)-"
        c.getPendingNotificationRequests { r in c.removePendingNotificationRequests(withIdentifiers: r.map { $0.identifier }.filter { $0.hasPrefix(pre) }) }
        c.getDeliveredNotifications { r in c.removeDeliveredNotifications(withIdentifiers: r.map { $0.request.identifier }.filter { $0.hasPrefix(pre) }) }
    }

    func almTap(_ id: String) {
        let js = "window.__almTap&&window.__almTap(\"\(id.replacingOccurrences(of: "\"", with: ""))\")"
        web.evaluateJavaScript(js, completionHandler: nil)
    }

}
