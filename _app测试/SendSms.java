import android.content.Context;
import android.content.Intent;

public class SendSms {
    public static void main(String[] args) throws Exception {
        String hex = args[0].trim();
        byte[] pdu = new byte[hex.length() / 2];
        for (int i = 0; i < pdu.length; i++) {
            pdu[i] = (byte) Integer.parseInt(hex.substring(i * 2, i * 2 + 2), 16);
        }
        Class<?> at = Class.forName("android.app.ActivityThread");
        Object thread;
        try {
            java.lang.reflect.Constructor<?> ctor = at.getDeclaredConstructor(boolean.class);
            ctor.setAccessible(true);
            thread = ctor.newInstance(Boolean.FALSE);
        } catch (Throwable t1) {
            thread = at.getMethod("systemMain").invoke(null);
        }
        Context ctx = (Context) at.getMethod("getSystemContext").invoke(thread);
        Intent i = new Intent("android.provider.Telephony.SMS_RECEIVED");
        i.putExtra("pdus", new byte[][]{pdu});
        ctx.sendBroadcast(i);
        System.out.println("SMS_BROADCAST_SENT");
    }
}
