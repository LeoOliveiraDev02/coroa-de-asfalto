package br.leonardo.coroadeasfalto;

import java.io.BufferedInputStream;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.PublicKey;
import java.security.Signature;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Collection;
import java.util.Collections;
import java.util.Deque;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.atomic.AtomicLong;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;

/**
 * Arquivos do jogo que ficam fora do aplicativo. Uma lista assinada diz o que cada versão tem; cada arquivo é guardado pelo
 * próprio resumo (sha256), então uma atualização só baixa o que mudou e a versão antiga segue inteira até a nova ficar pronta.
 * Não usa nada do Android, para poder ser testado no computador.
 */
final class Pacotes {
  static final class Arq { String sha, nome; long tam, pos; int pac; }

  static final class Lista {
    int num, app;
    String versao = "", nota = "";
    final List<String> urls = new ArrayList<>();
    final Map<String, Arq> nomes = new HashMap<>(), unicos = new HashMap<>();
    long total;
  }

  static final class Parou extends IOException { Parou() { super("parou"); } }
  /** Problema que tentar de novo não resolve. */
  static final class Grave extends IOException { Grave(String m) { super(m); } }

  static final int LINHAS = 4, FALHAS = 9;
  static final long TRECHO = 48L << 20, FOLGA = 150L << 20;
  final File pasta;
  final PublicKey chave;
  final String[] fontes;
  int espera = 1000; // primeira pausa entre tentativas, em milissegundos

  volatile Lista ativa, nova;
  volatile String fase = "parado", erro = "";
  volatile boolean parar;
  final AtomicLong feito = new AtomicLong();
  volatile long alvo;
  private byte[] bytesNova;
  private Thread obra;
  private final Set<HttpURLConnection> abertas = Collections.synchronizedSet(new HashSet<HttpURLConnection>());

  Pacotes(File pasta, PublicKey chave, String... fontes) {
    this.pasta = pasta;
    this.chave = chave;
    this.fontes = fontes;
    pasta.mkdirs();
    try { ativa = le(tudo(new FileInputStream(new File(pasta, "lista.txt")))); } catch (Exception e) { /* primeira vez */ }
    try { byte[] b = tudo(new FileInputStream(new File(pasta, "nova.txt"))); Lista l = le(b); if (maisNova(l)) { nova = l; bytesNova = b; } } catch (Exception e) { /* nada guardado */ }
  }

  /** Lista que vem dentro do aplicativo: a primeira tela já sabe o tamanho, mesmo sem internet. */
  void semente(byte[] b) { if (ativa == null && nova == null) try { nova = le(b); bytesNova = b; } catch (IOException e) { /* a da internet serve */ } }

  boolean maisNova(Lista l) { return ativa == null || l.num > ativa.num; }

  // ---------- lista ----------

  Lista le(byte[] b) throws IOException {
    int c = b.length - 1;
    while (c > 0 && b[c - 1] != '\n') c--;
    if (c > 0 && b[b.length - 1] == '\n') { c = b.length - 2; while (c > 0 && b[c - 1] != '\n') c--; }
    String fim = new String(b, c, b.length - c, StandardCharsets.UTF_8).trim();
    if (!fim.startsWith("assina ")) throw new IOException("lista cortada");
    try {
      Signature s = Signature.getInstance("SHA256withRSA");
      s.initVerify(chave);
      s.update(b, 0, c);
      if (!s.verify(hex(fim.substring(7).trim()))) throw new IOException("assinatura da lista não confere");
    } catch (IOException e) { throw e; } catch (Exception e) { throw new IOException("assinatura: " + e.getMessage()); }
    Lista l = new Lista();
    for (String n : new String(b, 0, c, StandardCharsets.UTF_8).split("\n")) {
      int e = n.indexOf(' ');
      if (e < 0) continue;
      String k = n.substring(0, e), v = n.substring(e + 1);
      switch (k) {
        case "num": l.num = Integer.parseInt(v); break;
        case "app": l.app = Integer.parseInt(v); break;
        case "versao": l.versao = v; break;
        case "nota": l.nota = v; break;
        case "pacote": if (!v.startsWith("https://") && !v.startsWith("http://127.0.0.1")) throw new IOException("endereço"); l.urls.add(v); break;
        case "f": {
          String[] q = v.split(" ", 5);
          Arq a = new Arq();
          a.sha = q[0];
          a.tam = Long.parseLong(q[1]);
          a.pac = Integer.parseInt(q[2]);
          a.pos = Long.parseLong(q[3]);
          a.nome = q[4];
          if (!a.sha.matches("[0-9a-f]{64}") || a.nome.contains("..") || a.pac >= l.urls.size() || a.pos < 0 || a.tam < 0) throw new IOException("linha ruim");
          l.nomes.put(a.nome, a);
          if (!l.unicos.containsKey(a.sha)) { l.unicos.put(a.sha, a); l.total += a.tam; }
          break;
        }
        default: // linha de uma versão futura: ignora
      }
    }
    if (l.nomes.isEmpty()) throw new IOException("lista vazia");
    return l;
  }

  /** Pergunta ao GitHub se há versão nova. Verdadeiro se há algo a baixar. */
  boolean procura() throws IOException {
    IOException pior = null;
    for (String u : fontes) {
      try {
        HttpURLConnection c = liga(u);
        byte[] b;
        try {
          if (c.getResponseCode() != 200) throw new IOException("resposta " + c.getResponseCode());
          b = tudo(c.getInputStream());
        } finally { c.disconnect(); }
        Lista l = le(b);
        synchronized (this) {
          if (ocupado() && Thread.currentThread() != obra) return nova != null; // não troca o alvo no meio de um download
          if (!maisNova(l)) { if (nova == null || !maisNova(nova)) { nova = null; bytesNova = null; } return nova != null; }
          if (nova == null || l.num >= nova.num) { grava(new File(pasta, "nova.txt"), b); nova = l; bytesNova = b; }
        }
        return true;
      } catch (IOException e) { pior = e; }
    }
    throw pior == null ? new IOException("sem endereço") : pior;
  }

  // ---------- arquivos guardados ----------

  File arq(String sha) { return new File(new File(pasta, sha.substring(0, 2)), sha); }
  boolean tem(Arq a) { File f = arq(a.sha); return f.length() == a.tam && f.isFile(); }

  List<Arq> falta(Lista l) { List<Arq> r = new ArrayList<>(); for (Arq a : l.unicos.values()) if (!tem(a)) r.add(a); return r; }
  long pesoFalta(Lista l) { long t = 0; for (Arq a : falta(l)) t += a.tam; return t; }
  boolean completa() { Lista l = ativa; return l != null && falta(l).isEmpty(); }

  /** Arquivo do jogo pelo nome, ou nulo. */
  File abre(String nome) { Lista l = ativa; Arq a = l == null ? null : l.nomes.get(nome); if (a == null) return null; File f = arq(a.sha); return f.isFile() ? f : null; }

  private Lista mira() { return nova != null ? nova : ativa; }

  /** Tudo no lugar: passa a usar a versão nova e apaga o que sobrou da antiga. */
  private synchronized void ativar(Lista l) throws IOException {
    if (l == nova) {
      grava(new File(pasta, "lista.txt"), bytesNova);
      ativa = l;
      nova = null;
      bytesNova = null;
      new File(pasta, "nova.txt").delete();
    }
    File[] ds = pasta.listFiles();
    if (ds != null) for (File d : ds) {
      File[] fs = d.isDirectory() ? d.listFiles() : null;
      if (fs != null) for (File f : fs) if (!ativa.unicos.containsKey(f.getName())) f.delete();
    }
  }

  // ---------- trabalhos, um por vez ----------

  interface Fonte { InputStream abre() throws IOException; }

  boolean ocupado() { Thread t = obra; return t != null && t.isAlive(); }
  void pausa() { parar = true; synchronized (abertas) { for (HttpURLConnection c : new ArrayList<>(abertas)) { try { c.disconnect(); } catch (Exception e) { /* já fechou */ } } } }

  /** Baixa o que falta. Se vier um arquivo do celular (APK antigo), aproveita primeiro tudo o que servir dele. */
  synchronized boolean comeca(final Fonte doCelular) {
    if (ocupado()) return false;
    parar = false;
    erro = "";
    fase = doCelular != null ? "copiando" : "baixando";
    obra = new Thread(() -> {
      try {
        if (nova == null && ativa == null || doCelular == null && nova == null) try { procura(); } catch (IOException e) { if (mira() == null) throw e; }
        Lista l = mira();
        if (l == null) throw new IOException("sem lista");
        List<Arq> f = falta(l);
        long pesa = 0;
        for (Arq a : f) pesa += a.tam;
        feito.set(l.total - pesa);
        alvo = l.total;
        if (pesa > 0 && pasta.getUsableSpace() < pesa + FOLGA) throw new Grave("espaco " + (pesa + FOLGA));
        if (doCelular != null) { int n = aproveita(l, f, doCelular); f = falta(l); if (n == 0 && !f.isEmpty()) throw new Grave("naoserve"); }
        if (!f.isEmpty()) { fase = "baixando"; baixa(l, f); }
        if (!falta(l).isEmpty()) throw new IOException("faltou arquivo");
        ativar(l);
        fase = "pronto";
      } catch (Parou e) { fase = "pausado"; } catch (Grave e) { erro = e.getMessage(); fase = "erro"; } catch (Throwable e) { erro = parar ? "" : pasta.getUsableSpace() < 20L << 20 ? "espaco 0" : "internet"; fase = parar ? "pausado" : "erro"; }
    }, "pacotes");
    obra.start();
    return true;
  }

  /** Confere cada arquivo guardado e apaga os estragados. Depois é só baixar de novo. */
  synchronized boolean confere() {
    if (ocupado() || ativa == null) return false;
    parar = false;
    erro = "";
    fase = "conferindo";
    feito.set(0);
    alvo = ativa.total;
    obra = new Thread(() -> {
      try {
        int ruins = 0;
        for (Arq a : ativa.unicos.values()) {
          if (parar) throw new Parou();
          if (!tem(a)) { ruins++; continue; }
          MessageDigest m = sha();
          soma(arq(a.sha), m);
          if (!a.sha.equals(txt(m.digest()))) { arq(a.sha).delete(); ruins++; }
          feito.addAndGet(a.tam);
        }
        erro = ruins > 0 ? "ruins " + ruins : "";
        fase = ruins > 0 ? "erro" : "conferido";
      } catch (Parou e) { fase = "pausado"; } catch (Exception e) { erro = "ruins 0"; fase = "erro"; }
    }, "confere");
    obra.start();
    return true;
  }

  // ---------- aproveitar um APK já baixado ----------

  private int aproveita(Lista l, List<Arq> falta, Fonte fonte) throws IOException {
    Set<Long> tams = new HashSet<>();
    for (Arq a : falta) tams.add(a.tam);
    int bons = 0;
    byte[] b = new byte[1 << 18];
    File t = new File(pasta, "copia.parte");
    try (InputStream e = fonte.abre(); ZipInputStream z = new ZipInputStream(new BufferedInputStream(e, 1 << 20))) {
      ZipEntry n;
      while ((n = z.getNextEntry()) != null) {
        if (parar) throw new Parou();
        if (n.isDirectory() || n.getSize() >= 0 && !tams.contains(n.getSize())) continue;
        MessageDigest m = sha();
        long tam = 0;
        try (OutputStream o = new FileOutputStream(t)) {
          for (int k; (k = z.read(b)) > 0; ) { if (parar) throw new Parou(); o.write(b, 0, k); m.update(b, 0, k); tam += k; }
        }
        Arq a = l.unicos.get(txt(m.digest()));
        if (a == null || a.tam != tam || tem(a)) continue;
        poe(t, a);
        feito.addAndGet(tam);
        bons++;
      }
    } catch (Parou x) { throw x; } catch (IOException | RuntimeException x) {
      if (parar) throw new Parou();
      if (pasta.getUsableSpace() < 20L << 20) throw new Grave("espaco 0");
      // arquivo cortado: fica com o que deu certo e a internet completa
    } finally { t.delete(); }
    return bons;
  }

  // ---------- baixar ----------

  private static final class Trecho { int pac; final List<Arq> l = new ArrayList<>(); }

  /** Junta arquivos vizinhos do mesmo pacote num pedido só. */
  static Deque<Trecho> trechos(List<Arq> f) {
    List<Arq> o = new ArrayList<>(f);
    Collections.sort(o, (a, b) -> a.pac != b.pac ? Integer.compare(a.pac, b.pac) : Long.compare(a.pos, b.pos));
    Deque<Trecho> r = new ArrayDeque<>();
    Trecho t = null;
    long ini = 0, fim = 0;
    for (Arq a : o) {
      if (t == null || a.pac != t.pac || a.pos - fim > 200000 || a.pos + a.tam - ini > TRECHO) { t = new Trecho(); t.pac = a.pac; r.add(t); ini = a.pos; }
      t.l.add(a);
      fim = a.pos + a.tam;
    }
    return r;
  }

  private void baixa(final Lista l, List<Arq> f) throws IOException {
    final Deque<Trecho> fila = trechos(f);
    final IOException[] mal = new IOException[1];
    // pedaços que ficaram pela metade contam como já baixados
    for (Arq a : f) feito.addAndGet(Math.min(a.tam, parte(a).length()));
    List<Thread> ts = new ArrayList<>();
    for (int i = 0; i < LINHAS; i++) {
      Thread t = new Thread(() -> {
        while (true) {
          Trecho q;
          synchronized (fila) { if (mal[0] != null) return; q = fila.poll(); }
          if (q == null) return;
          try { insiste(l, q, mal); } catch (IOException e) { synchronized (fila) { if (mal[0] == null) mal[0] = e; } return; }
        }
      }, "baixa" + i);
      ts.add(t);
      t.start();
    }
    for (Thread t : ts) while (true) try { t.join(); break; } catch (InterruptedException e) { parar = true; }
    if (parar) throw new Parou();
    if (mal[0] != null) throw mal[0];
  }

  private void insiste(Lista l, Trecho q, IOException[] mal) throws IOException {
    int falhas = 0;
    while (true) {
      if (parar) throw new Parou();
      if (mal[0] != null) return;
      long antes = guardado(q.l);
      try { if (pega(l, q)) return; throw new IOException("cortou"); } catch (Parou | Grave e) { throw e; } catch (IOException e) {
        if (parar) throw new Parou();
        if (pasta.getUsableSpace() < 20L << 20) throw new Grave("espaco 0");
        falhas = guardado(q.l) > antes ? 1 : falhas + 1;
        if (falhas >= FALHAS) throw e;
        long ate = System.currentTimeMillis() + Math.min(20000L, (long) espera << (falhas - 1));
        while (System.currentTimeMillis() < ate && !parar) try { Thread.sleep(100); } catch (InterruptedException x) { parar = true; }
      }
    }
  }

  private long guardado(List<Arq> l) { long t = 0; for (Arq a : l) t += tem(a) ? a.tam : parte(a).length(); return t; }
  private File parte(Arq a) { return new File(new File(pasta, a.sha.substring(0, 2)), a.sha + ".parte"); }

  /** Um pedido ao GitHub: continua de onde o último parou e só dá nome final ao arquivo que confere. */
  private boolean pega(Lista l, Trecho q) throws IOException {
    int i = 0;
    while (i < q.l.size() && tem(q.l.get(i))) i++;
    if (i == q.l.size()) return true;
    Arq a = q.l.get(i), z = q.l.get(q.l.size() - 1);
    long tinha = parte(a).length();
    if (tinha > a.tam) { feito.addAndGet(-Math.min(a.tam, tinha)); parte(a).delete(); tinha = 0; }
    if (tinha == a.tam) { MessageDigest m = sha(); if (tinha > 0) soma(parte(a), m); fecha(a, m); return pega(l, q); }
    long onde = a.pos + tinha, fim = z.pos + z.tam;
    HttpURLConnection c = liga(l.urls.get(a.pac));
    abertas.add(c);
    try {
      c.setRequestProperty("Range", "bytes=" + onde + "-" + (fim - 1));
      int r = c.getResponseCode();
      if (r == 404 || r == 410) throw new Grave("sumiu");
      if (r != 206 && r != 200) throw new IOException("resposta " + r);
      try (InputStream e = new BufferedInputStream(c.getInputStream(), 1 << 17)) {
        if (r == 200) pula(e, onde);
        byte[] b = new byte[1 << 16];
        for (; i < q.l.size(); i++) {
          a = q.l.get(i);
          if (a.pos + a.tam <= onde && tem(a)) continue;
          MessageDigest m = sha();
          File t = parte(a);
          t.getParentFile().mkdirs();
          long ja = t.length();
          if (onde != a.pos + ja) { // pedaço antigo no meio do caminho: recomeça esse arquivo
            if (ja > 0) { feito.addAndGet(-Math.min(a.tam, ja)); t.delete(); ja = 0; }
            if (a.pos < onde) throw new IOException("ordem");
            pula(e, a.pos - onde);
            onde = a.pos;
          }
          if (ja > 0) soma(t, m);
          try (OutputStream o = new FileOutputStream(t, ja > 0)) {
            for (long resta = a.tam - ja; resta > 0; ) {
              if (parar) throw new Parou();
              int k = e.read(b, 0, (int) Math.min(b.length, resta));
              if (k < 0) throw new IOException("fim antes da hora");
              o.write(b, 0, k);
              m.update(b, 0, k);
              resta -= k;
              onde += k;
              feito.addAndGet(k);
            }
          }
          fecha(a, m);
        }
      }
      return true;
    } finally { abertas.remove(c); c.disconnect(); }
  }

  private void fecha(Arq a, MessageDigest m) throws IOException {
    File t = parte(a);
    if (!t.exists()) { t.getParentFile().mkdirs(); new FileOutputStream(t).close(); }
    if (!a.sha.equals(txt(m.digest()))) { t.delete(); feito.addAndGet(-a.tam); throw new IOException("não confere"); }
    poe(t, a);
  }

  private void poe(File t, Arq a) throws IOException {
    File f = arq(a.sha);
    f.getParentFile().mkdirs();
    if (!t.renameTo(f)) { f.delete(); if (!t.renameTo(f)) throw new IOException("guardar"); }
    parte(a).delete();
  }

  // ---------- miudezas ----------

  private static HttpURLConnection liga(String u) throws IOException {
    HttpURLConnection c = (HttpURLConnection) new URL(u).openConnection();
    c.setConnectTimeout(15000);
    c.setReadTimeout(25000);
    c.setUseCaches(false);
    c.setRequestProperty("Accept-Encoding", "identity");
    c.setRequestProperty("User-Agent", "CoroaDeAsfalto");
    return c;
  }
  private static void pula(InputStream e, long n) throws IOException { byte[] b = new byte[1 << 15]; while (n > 0) { int k = e.read(b, 0, (int) Math.min(b.length, n)); if (k < 0) throw new IOException("curto"); n -= k; } }
  private static void soma(File f, MessageDigest m) throws IOException { byte[] b = new byte[1 << 18]; try (InputStream e = new FileInputStream(f)) { for (int k; (k = e.read(b)) > 0; ) m.update(b, 0, k); } }
  private static MessageDigest sha() { try { return MessageDigest.getInstance("SHA-256"); } catch (Exception e) { throw new IllegalStateException(e); } }
  private static byte[] tudo(InputStream e) throws IOException { try (InputStream i = e) { ByteArrayOutputStream o = new ByteArrayOutputStream(); byte[] b = new byte[1 << 15]; for (int k; (k = i.read(b)) > 0; ) o.write(b, 0, k); return o.toByteArray(); } }
  private static void grava(File f, byte[] b) throws IOException { File t = new File(f.getPath() + ".tmp"); try (FileOutputStream o = new FileOutputStream(t)) { o.write(b); o.getFD().sync(); } if (!t.renameTo(f)) { f.delete(); if (!t.renameTo(f)) throw new IOException("guardar"); } }
  static String txt(byte[] b) { char[] c = new char[b.length * 2]; for (int i = 0; i < b.length; i++) { c[i * 2] = Character.forDigit(b[i] >> 4 & 15, 16); c[i * 2 + 1] = Character.forDigit(b[i] & 15, 16); } return new String(c); }
  static byte[] hex(String s) { byte[] b = new byte[s.length() / 2]; for (int i = 0; i < b.length; i++) b[i] = (byte) Integer.parseInt(s.substring(i * 2, i * 2 + 2), 16); return b; }

  /** Situação para a tela, em JSON. */
  String estado(int app, boolean chip) {
    Lista l = mira();
    boolean oc = ocupado();
    return "{\"fase\":\"" + fase + "\",\"ocupado\":" + oc + ",\"erro\":\"" + erro + "\",\"feito\":" + feito.get() + ",\"alvo\":" + alvo + ",\"tem\":" + (ativa != null) + ",\"atual\":" + q(ativa == null ? "" : ativa.versao)
      + ",\"nova\":" + (nova != null) + ",\"versao\":" + q(l == null ? "" : l.versao) + ",\"nota\":" + q(l == null ? "" : l.nota) + ",\"falta\":" + (l == null || oc ? -1 : pesoFalta(l)) + ",\"total\":" + (l == null ? 0 : l.total)
      + ",\"livre\":" + pasta.getUsableSpace() + ",\"velho\":" + (l != null && l.app > app) + ",\"chip\":" + chip + "}";
  }
  private static String q(String s) { return "\"" + s.replace("\\", "\\\\").replace("\"", "\\\"") + "\""; }
}
