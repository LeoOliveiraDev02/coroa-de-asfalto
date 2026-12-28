package br.leonardo.coroadeasfalto;

import android.app.Activity;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Context;
import android.content.Intent;
import android.content.pm.ActivityInfo;
import android.content.pm.PackageManager;
import android.content.pm.Signature;
import android.media.AudioManager;
import android.net.ConnectivityManager;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.view.Display;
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
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileNotFoundException;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.security.PublicKey;
import java.security.cert.CertificateFactory;
import java.util.HashMap;
import java.util.Map;

/** Abre o jogo em tela cheia. O aplicativo é pequeno: os arquivos do jogo são baixados uma vez e depois ele roda sem internet. */
public class Jogo extends Activity {
  // endereço reservado pelo Android para arquivos do próprio aplicativo; nunca sai do aparelho
  static final String CASA = "appassets.androidplatform.net";
  static final Map<String, String> TIPOS = new HashMap<>();
  static {
    String[][] t = {{"html", "text/html"}, {"js", "text/javascript"}, {"mjs", "text/javascript"}, {"css", "text/css"}, {"json", "application/json"}, {"webp", "image/webp"}, {"png", "image/png"}, {"jpg", "image/jpeg"}, {"svg", "image/svg+xml"}, {"woff2", "font/woff2"}, {"glb", "model/gltf-binary"}};
    for (String[] q : t) TIPOS.put(q[0], q[1]);
  }
  static final int PEDE_APK = 7;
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
    ritmo();
    abrir();
    procura();
  }

  /** Pede à tela 60 trocas por segundo, na mesma resolução: quadro sempre com a mesma duração e menos calor. */
  void ritmo() {
    if (Build.VERSION.SDK_INT < 23) return;
    try {
      Display d = getWindowManager().getDefaultDisplay();
      Display.Mode atual = d.getMode(), bom = null;
      for (Display.Mode m : d.getSupportedModes())
        if (m.getPhysicalWidth() == atual.getPhysicalWidth() && m.getPhysicalHeight() == atual.getPhysicalHeight() && Math.abs(m.getRefreshRate() - 60f) < 1.5f) bom = m;
      if (bom == null) return;
      WindowManager.LayoutParams p = getWindow().getAttributes();
      p.preferredDisplayModeId = bom.getModeId();
      getWindow().setAttributes(p);
    } catch (Exception e) { /* tela sem troca de ritmo: segue como está */ }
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
    tela.loadUrl("https://" + CASA + (pacotes(this).completa() ? "/index.html" : "/app/baixar.html"));
  }

  WebResourceResponse arquivo(WebResourceRequest r) {
    String c = r.getUrl().getPath();
    if (CASA.equals(r.getUrl().getHost()) && c != null && !c.contains("..")) {
      try {
        String t = TIPOS.get(c.substring(c.lastIndexOf('.') + 1));
        boolean texto = t != null && (t.startsWith("text/") || t.endsWith("json"));
        InputStream e;
        if (c.startsWith("/app/")) e = getAssets().open(c.substring(1)); // tela de download, dentro do aplicativo
        else {
          File f = pacotes(this).abre(c.substring(1));
          if (f == null) throw new FileNotFoundException(c);
          e = new FileInputStream(f);
        }
        Map<String, String> h = new HashMap<>();
        h.put("Cache-Control", "no-store"); // depois de uma atualização, nada da versão antiga
        return new WebResourceResponse(t == null ? "application/octet-stream" : t, texto ? "utf-8" : null, 200, "OK", h, e);
      } catch (IOException e) { /* arquivo ausente: cai no 404 abaixo */ }
    }
    return new WebResourceResponse("text/plain", "utf-8", 404, "Not Found", new HashMap<String, String>(), new ByteArrayInputStream(new byte[0]));
  }

  // ---------- arquivos do jogo ----------

  static final String REPO = "LeoOliveiraDev02/coroa-de-asfalto";
  static volatile Pacotes pac;

  /** Um só para o aplicativo inteiro: o download segue mesmo se a tela for refeita. Fica fora da cópia de segurança do Android, que é só para a carreira. */
  static synchronized Pacotes pacotes(Context c) {
    if (pac == null) {
      pac = new Pacotes(new File(c.getNoBackupFilesDir(), "dados"), chave(c), "https://raw.githubusercontent.com/" + REPO + "/main/pacotes/lista.txt", "https://cdn.jsdelivr.net/gh/" + REPO + "@main/pacotes/lista.txt");
      try (InputStream e = c.getAssets().open("app/lista.txt")) {
        ByteArrayOutputStream o = new ByteArrayOutputStream();
        byte[] b = new byte[1 << 15];
        for (int k; (k = e.read(b)) > 0; ) o.write(b, 0, k);
        pac.semente(o.toByteArray());
      } catch (IOException x) { /* a lista vem da internet */ }
      File velho = new File(c.getNoBackupFilesDir(), "hd"); // pacote HD solto das versões 0.6 a 0.8
      File[] l = velho.listFiles();
      if (l != null) { for (File f : l) f.delete(); velho.delete(); }
    }
    return pac;
  }

  /** A lista precisa vir assinada com a mesma chave deste aplicativo. */
  @SuppressWarnings("deprecation")
  static PublicKey chave(Context c) {
    try {
      Signature[] s = Build.VERSION.SDK_INT >= 28
        ? c.getPackageManager().getPackageInfo(c.getPackageName(), PackageManager.GET_SIGNING_CERTIFICATES).signingInfo.getApkContentsSigners()
        : c.getPackageManager().getPackageInfo(c.getPackageName(), PackageManager.GET_SIGNATURES).signatures;
      return CertificateFactory.getInstance("X.509").generateCertificate(new ByteArrayInputStream(s[0].toByteArray())).getPublicKey();
    } catch (Exception e) { return null; }
  }

  int versaoApp() { try { return getPackageManager().getPackageInfo(getPackageName(), 0).versionCode; } catch (Exception e) { return 0; } }

  boolean noChip() {
    try { ConnectivityManager m = (ConnectivityManager) getSystemService(CONNECTIVITY_SERVICE); return m != null && m.isActiveNetworkMetered(); } catch (Exception e) { return false; }
  }

  void vai(final String pagina) { runOnUiThread(() -> { if (tela != null) tela.loadUrl("https://" + CASA + pagina); }); }

  // pergunta ao GitHub sem atrasar a abertura; o título mostra o aviso quando a resposta chega
  void procura() {
    new Thread(() -> {
      try { if (pacotes(this).procura()) runOnUiThread(() -> { if (tela != null) tela.evaluateJavascript("window.temNovo&&temNovo()", null); }); } catch (Exception e) { /* sem internet: joga com o que tem */ }
    }, "procura").start();
  }

  void trabalha(Pacotes.Fonte f) {
    if (!pacotes(this).comeca(f)) return;
    runOnUiThread(() -> {
      try {
        Intent i = new Intent(this, Baixa.class);
        if (Build.VERSION.SDK_INT >= 26) startForegroundService(i); else startService(i);
      } catch (Exception e) { /* sem o aviso fixo, baixa do mesmo jeito enquanto o jogo estiver aberto */ }
      if (tela != null) tela.evaluateJavascript("window.olha&&olha()", null);
    });
  }

  @Override protected void onActivityResult(int q, int r, Intent d) {
    super.onActivityResult(q, r, d);
    if (q != PEDE_APK || r != RESULT_OK || d == null || d.getData() == null) return;
    final Uri u = d.getData();
    trabalha(() -> { InputStream e = getApplicationContext().getContentResolver().openInputStream(u); if (e == null) throw new IOException("abrir"); return e; });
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
    /** Situação dos arquivos do jogo, em JSON. */
    @JavascriptInterface public String dados() { return pacotes(Jogo.this).estado(versaoApp(), noChip()); }
    @JavascriptInterface public void baixar() {
      if (Build.VERSION.SDK_INT >= 33) runOnUiThread(() -> { try { requestPermissions(new String[]{"android.permission.POST_NOTIFICATIONS"}, 1); } catch (Exception e) { /* só o aviso fixo depende disso */ } });
      trabalha(null);
    }
    @JavascriptInterface public void pausar() { pacotes(Jogo.this).pausa(); }
    @JavascriptInterface public void conferir() { pacotes(Jogo.this).confere(); }
    /** Aproveita um APK completo que já está no celular. */
    @JavascriptInterface public void usarArquivo() {
      runOnUiThread(() -> { try { startActivityForResult(new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*"), PEDE_APK); } catch (Exception e) { tela.evaluateJavascript("window.semLista&&semLista()", null); } });
    }
    /** -1 sem internet, 0 nada novo, 1 tem versão nova. */
    @JavascriptInterface public int procurar() { try { return pacotes(Jogo.this).procura() ? 1 : 0; } catch (Exception e) { return -1; } }
    @JavascriptInterface public void telaDados() { vai("/app/baixar.html"); }
    @JavascriptInterface public void jogar() { if (pacotes(Jogo.this).completa()) vai("/index.html"); }
    @JavascriptInterface public void pegarApp() {
      runOnUiThread(() -> { try { startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse("https://github.com/" + REPO + "/releases/latest/download/coroa-de-asfalto-completo.apk"))); } catch (Exception e) { /* sem navegador */ } });
    }
    @JavascriptInterface public void copiar(final String t) {
      runOnUiThread(() -> { ClipboardManager c = (ClipboardManager) getSystemService(CLIPBOARD_SERVICE); if (c != null) c.setPrimaryClip(ClipData.newPlainText("Carreira", t)); });
    }
    /** Modo foto: guarda a imagem na galeria, em Imagens/Coroa de Asfalto. Não pede permissão. */
    @JavascriptInterface public boolean foto(String dados) {
      try {
        byte[] b = android.util.Base64.decode(dados.substring(dados.indexOf(',') + 1), android.util.Base64.DEFAULT);
        String nome = "coroa-" + System.currentTimeMillis() + ".jpg";
        if (Build.VERSION.SDK_INT >= 29) {
          android.content.ContentValues v = new android.content.ContentValues();
          v.put(android.provider.MediaStore.MediaColumns.DISPLAY_NAME, nome);
          v.put(android.provider.MediaStore.MediaColumns.MIME_TYPE, "image/jpeg");
          v.put(android.provider.MediaStore.MediaColumns.RELATIVE_PATH, "Pictures/Coroa de Asfalto");
          android.net.Uri u = getContentResolver().insert(android.provider.MediaStore.Images.Media.EXTERNAL_CONTENT_URI, v);
          if (u == null) return false;
          try (OutputStream o = getContentResolver().openOutputStream(u)) { o.write(b); }
        } else {
          File d = new File(getExternalFilesDir(null), "Fotos"); d.mkdirs();
          try (OutputStream o = new FileOutputStream(new File(d, nome))) { o.write(b); }
        }
        return true;
      } catch (Exception e) { return false; }
    }
    @JavascriptInterface public void tela(final String k) {
      runOnUiThread(() -> setRequestedOrientation("deitada".equals(k) ? ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE : "empe".equals(k) ? ActivityInfo.SCREEN_ORIENTATION_PORTRAIT : ActivityInfo.SCREEN_ORIENTATION_FULL_USER));
    }
  }
}
