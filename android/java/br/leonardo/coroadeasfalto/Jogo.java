package br.leonardo.coroadeasfalto;

import android.app.Activity;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Intent;
import android.content.pm.ActivityInfo;
import android.media.AudioManager;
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
import java.io.BufferedInputStream;
import java.io.ByteArrayInputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;

/** Abre o jogo guardado dentro do aplicativo, em tela cheia e sem internet. */
public class Jogo extends Activity {
  // endereço reservado pelo Android para arquivos do próprio aplicativo; nunca sai do aparelho
  static final String CASA = "appassets.androidplatform.net";
  static final Map<String, String> TIPOS = new HashMap<>();
  static {
    String[][] t = {{"html", "text/html"}, {"js", "text/javascript"}, {"mjs", "text/javascript"}, {"css", "text/css"}, {"json", "application/json"}, {"webp", "image/webp"}, {"png", "image/png"}, {"jpg", "image/jpeg"}, {"svg", "image/svg+xml"}, {"woff2", "font/woff2"}, {"glb", "model/gltf-binary"}};
    for (String[] q : t) TIPOS.put(q[0], q[1]);
  }
  static final int PEDE_HD = 7;
  WebView tela;
  volatile boolean copiandoHD;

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
    tela.loadUrl("https://" + CASA + "/index.html");
  }

  WebResourceResponse arquivo(WebResourceRequest r) {
    String c = r.getUrl().getPath();
    if (CASA.equals(r.getUrl().getHost()) && c != null && !c.contains("..")) {
      try {
        String t = TIPOS.get(c.substring(c.lastIndexOf('.') + 1));
        if (c.startsWith("/hd/")) {
          File f = new File(pastaHD(), c.substring(4));
          if (nomeHD(f.getName()) && f.isFile()) return new WebResourceResponse(t == null ? "application/octet-stream" : t, t == null ? null : "utf-8", new FileInputStream(f));
        }
        boolean texto = t != null && (t.startsWith("text/") || t.endsWith("json"));
        return new WebResourceResponse(t == null ? "application/octet-stream" : t, texto ? "utf-8" : null, getAssets().open("www" + c));
      } catch (IOException e) { /* arquivo ausente: cai no 404 abaixo */ }
    }
    return new WebResourceResponse("text/plain", "utf-8", 404, "Not Found", new HashMap<String, String>(), new ByteArrayInputStream(new byte[0]));
  }

  // pacote HD: fica fora da cópia de segurança do Android, que é só para a carreira
  File pastaHD() { return new File(getNoBackupFilesDir(), "hd"); }
  static boolean nomeHD(String n) { return n.matches("[A-Za-z0-9_]{1,80}\\.(bin|json)"); }

  @Override protected void onActivityResult(int q, int r, Intent d) {
    super.onActivityResult(q, r, d);
    if (q != PEDE_HD || r != RESULT_OK || d == null || copiandoHD) return;
    final List<Uri> l = new ArrayList<>();
    ClipData c = d.getClipData();
    if (c != null) for (int i = 0; i < c.getItemCount(); i++) l.add(c.getItemAt(i).getUri());
    else if (d.getData() != null) l.add(d.getData());
    copiandoHD = true;
    new Thread(() -> { copiarHD(l); copiandoHD = false; }, "hd").start();
  }

  // abre cada parte escolhida e guarda só arquivos do pacote; cada um entra com o nome final apenas depois de completo
  void copiarHD(List<Uri> l) {
    File p = pastaHD();
    p.mkdirs();
    long feito = 0, aviso = 0;
    int bons = 0;
    String erro = "";
    byte[] b = new byte[1 << 20];
    for (int i = 0; i < l.size(); i++) {
      try (InputStream e = getContentResolver().openInputStream(l.get(i)); ZipInputStream z = new ZipInputStream(new BufferedInputStream(e, 1 << 20))) {
        ZipEntry n;
        int dentro = 0;
        while ((n = z.getNextEntry()) != null) {
          String s = n.getName();
          if (n.isDirectory() || !nomeHD(s)) continue;
          File t = new File(p, s + ".parte"), f = new File(p, s);
          try (OutputStream o = new FileOutputStream(t)) {
            for (int k; (k = z.read(b)) > 0; ) {
              o.write(b, 0, k);
              feito += k;
              if (feito - aviso > 8L << 20) { aviso = feito; dizer(i + 1, l.size(), feito, ""); }
            }
          } catch (IOException x) { t.delete(); throw x; }
          if (!t.renameTo(f)) { f.delete(); if (!t.renameTo(f)) throw new IOException("guardar"); }
          dentro++;
        }
        if (dentro == 0) erro = "nenhuma textura em um dos arquivos"; else bons++;
      } catch (Exception x) { erro = getNoBackupFilesDir().getUsableSpace() < 50L << 20 ? "faltou espaço no celular" : "um dos arquivos está incompleto"; }
    }
    dizer(-bons, l.size(), feito, erro);
  }

  void dizer(int parte, int total, long feito, String erro) {
    final String s = "window.hdParte&&hdParte(" + parte + "," + total + "," + (feito >> 20) + ",'" + erro + "')";
    runOnUiThread(() -> { if (tela != null) tela.evaluateJavascript(s, null); });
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
    @JavascriptInterface public String hdArquivos() { String[] l = pastaHD().list(); StringBuilder s = new StringBuilder(); if (l != null) for (String n : l) if (nomeHD(n)) s.append(n).append('\n'); return s.toString(); }
    @JavascriptInterface public void hdEscolher() {
      runOnUiThread(() -> { if (copiandoHD) return; try { startActivityForResult(new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*").putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true), PEDE_HD); } catch (Exception e) { dizer(0, 0, 0, "este celular não abriu a lista de arquivos"); } });
    }
    @JavascriptInterface public void hdApagar() { File[] l = pastaHD().listFiles(); if (l != null) for (File f : l) f.delete(); }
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
