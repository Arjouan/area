package my.epitech.eu;

import android.content.Context;
import android.content.Intent;
import android.os.Bundle;
import android.util.Log;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Toast;

import androidx.activity.ComponentActivity;
import androidx.core.view.WindowCompat;


public class WebviewActivity extends ComponentActivity {
    private final Context mContext = this;
    private final static String TAG = "WebviewActivity";
    private WebView myWebView;
    @Override
    public void onCreate(Bundle savedInstanceState) {
        Log.i(TAG, "Start WebviewActivity");
        super.onCreate(savedInstanceState);
        WindowCompat.enableEdgeToEdge(getWindow());
        setContentView(R.layout.web_activity);

        Intent intent = getIntent();
        String server_address = intent.getStringExtra("server_address");
        WebView.setWebContentsDebuggingEnabled(true);
        myWebView = findViewById(R.id.web_view);
        WebSettings webSettings = myWebView.getSettings();
        webSettings.setJavaScriptEnabled(true);
        webSettings.setDomStorageEnabled(true);

        myWebView.setWebViewClient(new WebViewClient() {
            @Override
            public void onReceivedError(WebView view, int errorCode, String description, String failingUrl) {
                Log.e(TAG, "Failed to load URL");
                Log.e(TAG, "Error code : " + errorCode);
                Log.e(TAG, "description : " + description);
            }
            @Override
            public void onPageFinished(WebView view, String url) {
                Log.d(TAG, "Page loaded succesfully : " + url);
            }

        });
        if (server_address != null) {
            Log.d(TAG, "Loading webview");
            myWebView.loadUrl(server_address);
        } else {
            Toast.makeText(WebviewActivity.this, "Server address is null", Toast.LENGTH_LONG).show();
            Log.e(TAG, "Server address is null");
        }
    }

    @Override
    public void onBackPressed() {
        if (myWebView.canGoBack()) {
            myWebView.goBack();
        } else {
            super.onBackPressed();
        }
    }
}
