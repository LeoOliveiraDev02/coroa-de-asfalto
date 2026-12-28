package br.leonardo.coroadeasfalto;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.Service;
import android.content.Intent;
import android.content.pm.ServiceInfo;
import android.os.Build;
import android.os.Handler;
import android.os.IBinder;
import android.os.Looper;
import android.os.PowerManager;

/** Aviso fixo com o andamento: deixa o Android manter o download vivo com a tela apagada ou em outro aplicativo. */
public class Baixa extends Service {
  final Handler h = new Handler(Looper.getMainLooper());
  PowerManager.WakeLock acorda;

  @Override public IBinder onBind(Intent i) { return null; }

  @Override public int onStartCommand(Intent i, int f, int id) {
    try {
      if (Build.VERSION.SDK_INT >= 26) getSystemService(NotificationManager.class).createNotificationChannel(new NotificationChannel("dados", "Arquivos do jogo", NotificationManager.IMPORTANCE_LOW));
      if (Build.VERSION.SDK_INT >= 29) startForeground(1, aviso(), ServiceInfo.FOREGROUND_SERVICE_TYPE_DATA_SYNC); else startForeground(1, aviso());
      if (acorda == null) {
        acorda = ((PowerManager) getSystemService(POWER_SERVICE)).newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "coroa:dados");
        acorda.acquire(3 * 3600 * 1000L);
      }
    } catch (Exception e) { stopSelf(); return START_NOT_STICKY; }
    h.removeCallbacksAndMessages(null);
    h.postDelayed(this::olha, 1000);
    return START_NOT_STICKY;
  }

  void olha() {
    if (!Jogo.pacotes(this).ocupado()) { stopSelf(); return; }
    try { getSystemService(NotificationManager.class).notify(1, aviso()); } catch (Exception e) { /* sem permissão de aviso */ }
    h.postDelayed(this::olha, 1000);
  }

  @SuppressWarnings("deprecation")
  Notification aviso() {
    Pacotes p = Jogo.pacotes(this);
    long a = Math.max(1, p.alvo), f = Math.min(a, p.feito.get());
    Notification.Builder b = Build.VERSION.SDK_INT >= 26 ? new Notification.Builder(this, "dados") : new Notification.Builder(this);
    return b.setSmallIcon(getResources().getIdentifier("coroa", "drawable", getPackageName())).setContentTitle("Coroa de Asfalto").setContentText(("copiando".equals(p.fase) ? "Copiando do celular: " : "Baixando o jogo: ") + (f >> 20) + " de " + (a >> 20) + " MB")
      .setProgress(1000, (int) (f * 1000 / a), false).setOngoing(true).setOnlyAlertOnce(true)
      .setContentIntent(PendingIntent.getActivity(this, 0, new Intent(this, Jogo.class), PendingIntent.FLAG_IMMUTABLE)).build();
  }

  @Override public void onDestroy() {
    h.removeCallbacksAndMessages(null);
    if (acorda != null && acorda.isHeld()) acorda.release();
    super.onDestroy();
  }
}
