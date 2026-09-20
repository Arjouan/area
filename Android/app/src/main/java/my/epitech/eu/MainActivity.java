package my.epitech.eu;

import android.content.Context;
import android.content.Intent;
import android.os.Bundle;
import android.util.Log;
import android.view.KeyEvent;
import android.view.View;
import android.widget.EditText;
import android.widget.Toast;

import androidx.core.view.WindowCompat;
import androidx.appcompat.app.AppCompatActivity;

public class MainActivity extends AppCompatActivity {
    private final Context mContext = this;
    private final static String TAG = "MainAct";
    private EditText edittext;

    @Override
    public void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);
        WindowCompat.enableEdgeToEdge(getWindow());
        addKeyListener();
    }

    private void goToWebViewAct(String server_address) {
        Intent intent = new Intent(this, WebviewActivity.class);
        intent.putExtra("server_address", server_address);
        startActivity(intent);
    }

    private void addKeyListener() {

        // get edittext component
        edittext = findViewById(R.id.server_address);

        // add a keylistener to monitor the keaybord avitvity...
        if (edittext != null) {
            edittext.setOnKeyListener(new View.OnKeyListener() {
                public boolean onKey(View v, int keyCode, KeyEvent event) {

                    if ((event.getAction() == KeyEvent.ACTION_DOWN) && (keyCode == KeyEvent.KEYCODE_ENTER)) {
                        String server_address = edittext.getText().toString();
                        if (server_address.isEmpty()) {
                            Toast.makeText(MainActivity.this, "Server address is null", Toast.LENGTH_LONG).show();
                        } else {
                            Toast.makeText(MainActivity.this, edittext.getText().toString(), Toast.LENGTH_LONG).show();
                            goToWebViewAct(server_address);
                        }
                        return true;
                    }

                    return false;
                }
            });
        } else {
            Log.e(TAG, "failed to load edittext");
        }
    }
}