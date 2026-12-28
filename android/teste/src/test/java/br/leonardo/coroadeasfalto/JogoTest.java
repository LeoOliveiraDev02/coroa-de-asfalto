package br.leonardo.coroadeasfalto;
import static org.junit.Assert.*; import android.app.*; import android.content.*; import android.content.pm.ActivityInfo; import android.net.Uri; import android.webkit.*; import java.io.*; import java.nio.file.*; import java.security.*; import java.util.*; import org.junit.*; import org.junit.runner.RunWith; import org.robolectric.*; import org.robolectric.android.controller.*; import org.robolectric.annotation.Config; import org.robolectric.shadows.*;
@RunWith(RobolectricTestRunner.class) public class JogoTest {
  static final String B = "https://appassets.androidplatform.net/", C = "/home/claude/coroa/";
  static WebResourceRequest pede(String u) { return new WebResourceRequest() { public Uri getUrl() { return Uri.parse(u); } public boolean isForMainFrame() { return true; } public boolean isRedirect() { return false; } public boolean hasGesture() { return false; } public String getMethod() { return "GET"; } public Map<String,String> getRequestHeaders() { return new HashMap<>(); } }; }
  void roda(boolean grande) throws Exception {
    KeyStore ks = KeyStore.getInstance("PKCS12"); try (InputStream i = new FileInputStream(C + "android/chave.p12")) { ks.load(i, new String(Files.readAllBytes(Paths.get(C + "android/chave-senha.txt"))).toCharArray()); }
    File d = Files.createTempDirectory(Paths.get("/home/claude"), "robo").toFile(); Jogo.pac = new Pacotes(d, ks.getCertificate("coroa").getPublicKey()); Jogo.pac.semente(Files.readAllBytes(Paths.get(C + "pacotes/lista.txt")));
    ActivityController<Jogo> c = Robolectric.buildActivity(Jogo.class).setup(); Jogo a = c.get(); WebView w = a.tela; ShadowWebView s = Shadows.shadowOf(w); WebViewClient k = s.getWebViewClient(); Jogo.Ponte p = (Jogo.Ponte) s.getJavascriptInterface("App");
    assertEquals(B + "app/baixar.html", s.getLastLoadedUrl());
    for (String[] q : new String[][]{{"app/baixar.html","text/html"},{"app/fundo.webp","image/webp"},{"app/fontes/saira-latin-500-normal.woff2","font/woff2"}}) { WebResourceResponse r = k.shouldInterceptRequest(w, pede(B + q[0])); assertEquals(200, r.getStatusCode()); assertEquals(q[1], r.getMimeType()); assertTrue(r.getData().read() >= 0); }
    assertEquals(404, k.shouldInterceptRequest(w, pede(B + "index.html")).getStatusCode()); assertEquals(404, k.shouldInterceptRequest(w, pede("https://example.com/index.html")).getStatusCode()); assertEquals(404, k.shouldInterceptRequest(w, pede(B + "app/../classes.dex")).getStatusCode()); assertTrue(k.shouldOverrideUrlLoading(w, pede("https://example.com/")));
    assertTrue(p.dados(), p.dados().contains("\"tem\":false") && p.dados().contains("\"velho\":false") && p.dados().contains("\"falta\":18")); new org.json.JSONObject(p.dados()); p.jogar(); ShadowLooper.idleMainLooper(); assertEquals(B + "app/baixar.html", s.getLastLoadedUrl());
    // escolher o APK 0.9 na lista de arquivos do Android
    p.usarArquivo(); ShadowLooper.idleMainLooper(); Intent i = Shadows.shadowOf(a).getNextStartedActivityForResult().intent; assertEquals("android.intent.action.OPEN_DOCUMENT", i.getAction());
    Uri u = Uri.parse("content://teste/apk"); Shadows.shadowOf(a.getContentResolver()).registerInputStreamSupplier(u, () -> { try { return grande ? new FileInputStream("/home/claude/coroa-de-asfalto-completo.apk") : new ByteArrayInputStream(new byte[9]); } catch (IOException e) { throw new RuntimeException(e); } });
    a.onActivityResult(Jogo.PEDE_APK, Activity.RESULT_OK, new Intent().setData(u)); ShadowLooper.idleMainLooper(); Intent sv = Shadows.shadowOf(a).getNextStartedService(); assertEquals("br.leonardo.coroadeasfalto.Baixa", sv.getComponent().getClassName()); assertTrue(s.getLastEvaluatedJavascript().contains("olha"));
    ServiceController<Baixa> sc = Robolectric.buildService(Baixa.class, sv).create().startCommand(0, 1); Notification n = Shadows.shadowOf(sc.get()).getLastForegroundNotification(); assertNotNull(n); System.out.println("aviso: " + n.extras.get("android.text"));
    long t = System.currentTimeMillis(); while (Jogo.pac.ocupado() && System.currentTimeMillis() - t < 200000) Thread.sleep(50); ShadowLooper.idleMainLooper(2, java.util.concurrent.TimeUnit.SECONDS); assertTrue(Shadows.shadowOf(sc.get()).isStoppedBySelf()); sc.destroy(); System.out.println(p.dados());
    if (grande) {
      assertTrue(Jogo.pac.completa()); p.jogar(); ShadowLooper.idleMainLooper(); assertEquals(B + "index.html", s.getLastLoadedUrl());
      for (String[] q : new String[][]{{"index.html","text/html"},{"src/jogo/jogo.js","text/javascript"},{"estilo.css","text/css"},{"three/build/three.module.min.js","text/javascript"},{"hd/lista.json","application/json"},{"recursos/hq/c0-0.webp","image/webp"}}) { WebResourceResponse r = k.shouldInterceptRequest(w, pede(B + q[0])); assertEquals(q[0], q[1], r.getMimeType()); assertTrue(q[0], r.getData().read() >= 0); }
      assertEquals(404, k.shouldInterceptRequest(w, pede(B + "nada.js")).getStatusCode()); k.onRenderProcessGone(w, null); assertNotSame(w, a.tela); assertEquals(B + "index.html", Shadows.shadowOf(a.tela).getLastLoadedUrl());
    } else assertTrue(p.dados().contains("naoserve"));
    p.tela("deitada"); ShadowLooper.idleMainLooper(); assertEquals(ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE, a.getRequestedOrientation()); p.copiar("abc"); ShadowLooper.idleMainLooper(); assertEquals("abc", ((ClipboardManager) a.getSystemService("clipboard")).getPrimaryClip().getItemAt(0).getText().toString());
    p.pegarApp(); ShadowLooper.idleMainLooper(); a.onBackPressed(); c.windowFocusChanged(true).pause().stop().restart().start().resume().pause().stop().destroy(); System.out.println("OK Android API " + android.os.Build.VERSION.SDK_INT);
    for (File q : d.listFiles()) { if (q.isDirectory()) for (File z : q.listFiles()) z.delete(); q.delete(); } d.delete();
  }
  @Test @Config(sdk = 34) public void android14() throws Exception { roda(true); }
  @Test @Config(sdk = 31) public void android12() throws Exception { roda(false); }
  @Test @Config(sdk = 27) public void android8() throws Exception { roda(false); }
  @Test @Config(sdk = 34) public void semChave() throws Exception { Jogo.pac = null; Context x = RuntimeEnvironment.getApplication(); Pacotes p = Jogo.pacotes(x); assertFalse(p.completa()); assertTrue(p.estado(1, false).contains("\"tem\":false")); }
}
