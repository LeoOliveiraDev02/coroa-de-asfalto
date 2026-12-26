package br.leonardo.coroadeasfalto;

import android.app.Activity;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.pm.ActivityInfo;
import android.media.AudioManager;
import android.os.Build;
import android.os.Bundle;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.util.HashMap;
import java.util.Map;

/** Abre o jogo guardado dentro do aplicativo, em tela cheia e sem internet. */
public class Jogo extends Activity {
  // endereço reservado pelo Android para arquivos do próprio aplicativo; nunca sai do aparelho
  static final String CASA = "appassets.androidplatform.net";
  static final Map<String, String> TIPOS = new HashMap<>();
  static {
    String[][] t = {{"html", "text/html"}, {"js", "text/javascript"}, {"mjs", "text/javascript"}, {"css", "text/css"}, {"json", "application/json"}, {"webp", "image/webp"}, {"png", "image/png"}, {"jpg", "image/jpeg"}, {"svg", "image/svg+xml"}, {"woff2", "font/woff2"}, {"glb", "model/gltf-binary"}};
    for (String[] q : t) TIPOS.put(q[0], q[1]);
  }
  WebView tela;

  @Override protected void onCreate(Bundle b) {
    super.onCreate(b);
    getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
    if (Build.VERSION.SDK_INT >= 28) {
      WindowManager.LayoutParams p = getWindow().getAttributes();
      p.layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES;
      getWindow().setAttributes(p);
    }
    setVolumeControlStream(AudioManager.STREAM_MUSIC);
    abrir();
  }

  void abrir() {
    tela = new WebView(this);
    tela.setBackgroundColor(0xFF14110F);
    tela.setOverScrollMode(View.OVER_SCROLL_NEVER);
    WebSettings s = tela.getSettings();
    s.setJavaScriptEnabled(true);
    s.setDomStorageEnabled(true);
    s.setMediaPlaybackRequiresUserGesture(false);
    s.setAllowFileAccess(false);
    s.setAllowContentAccess(false);
    s.setSupportZoom(false);
    s.setTextZoom(100);
    tela.addJavascriptInterface(new Ponte(), "App");
    tela.setWebViewClient(new WebViewClient() {
      @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) { return arquivo(r); }
      @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) { return !CASA.equals(r.getUrl().getHost()); }
      @Override public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) {
        // se o sistema derrubar o desenho por falta de memória, reabre no título; a carreira está salva
        ((ViewGroup) v.getParent()).removeView(v);
        v.destroy();
        abrir();
        return true;
      }
    });
    setContentView(tela);
    cheia();
    tela.loadUrl("https://" + CASA + "/index.html");
  }

  WebResourceResponse arquivo(WebResourceRequest r) {
    String c = r.getUrl().getPath();
    if (CASA.equals(r.getUrl().getHost()) && c != null && !c.contains("..")) {
      try {
        String t = TIPOS.get(c.substring(c.lastIndexOf('.') + 1));
        boolean texto = t != null && (t.startsWith("text/") || t.endsWith("json"));
        return new WebResourceResponse(t == null ? "application/octet-stream" : t, texto ? "utf-8" : null, getAssets().open("www" + c));
      } catch (IOException e) { /* arquivo ausente: cai no 404 abaixo */ }
    }
    return new WebResourceResponse("text/plain", "utf-8", 404, "Not Found", new HashMap<String, String>(), new ByteArrayInputStream(new byte[0]));
  }

  @SuppressWarnings("deprecation")
  void cheia() {
    if (Build.VERSION.SDK_INT >= 30) {
      getWindow().setDecorFitsSystemWindows(false);
      WindowInsetsController c = getWindow().getDecorView().getWindowInsetsController();
      if (c != null) {
        c.hide(WindowInsets.Type.systemBars());
        c.setSystemBarsBehavior(WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
      }
    } else getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
  }

  @Override public void onWindowFocusChanged(boolean f) { super.onWindowFocusChanged(f); if (f) cheia(); }
  @Override protected void onPause() { tela.onPause(); super.onPause(); }
  @Override protected void onResume() { super.onResume(); tela.onResume(); cheia(); }
  @Override protected void onDestroy() { tela.destroy(); super.onDestroy(); }

  @SuppressWarnings("deprecation")
  @Override public void onBackPressed() {
    tela.evaluateJavascript("!!(window.voltar&&window.voltar())", v -> { if (!"true".equals(v)) moveTaskToBack(true); });
  }

  class Ponte {
    @JavascriptInterface public void copiar(final String t) {
      runOnUiThread(() -> { ClipboardManager c = (ClipboardManager) getSystemService(CLIPBOARD_SERVICE); if (c != null) c.setPrimaryClip(ClipData.newPlainText("Carreira", t)); });
    }
    @JavascriptInterface public void tela(final String k) {
      runOnUiThread(() -> setRequestedOrientation("deitada".equals(k) ? ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE : "empe".equals(k) ? ActivityInfo.SCREEN_ORIENTATION_PORTRAIT : ActivityInfo.SCREEN_ORIENTATION_FULL_USER));
    }
  }
}
