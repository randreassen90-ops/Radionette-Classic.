package no.radionette.remote

import android.app.Activity
import android.graphics.Color
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.text.InputType
import android.view.Gravity
import android.view.View
import android.widget.*
import org.json.JSONObject
import java.net.URL
import java.security.MessageDigest
import java.security.cert.X509Certificate
import java.util.concurrent.Executors
import javax.net.ssl.HttpsURLConnection
import javax.net.ssl.SSLContext
import javax.net.ssl.X509TrustManager

class MainActivity : Activity() {
    private val worker = Executors.newSingleThreadExecutor()
    private val handler = Handler(Looper.getMainLooper())
    private lateinit var address: EditText
    private lateinit var fingerprint: EditText
    private lateinit var token: EditText
    private lateinit var status: TextView
    private lateinit var title: TextView
    private lateinit var volumeLabel: TextView
    private lateinit var volume: SeekBar
    private lateinit var stations: LinearLayout
    private lateinit var play: Button
    private var connected = false
    private var pending = 0
    private val gold = Color.rgb(239, 188, 107)

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val scroll = ScrollView(this)
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(36, 42, 36, 42)
            setBackgroundColor(Color.rgb(16, 12, 9))
        }
        scroll.addView(root)
        setContentView(scroll)
        fun label(text: String, size: Float = 16f): TextView = TextView(this).apply {
            this.text = text; textSize = size; setTextColor(gold); setPadding(0, 12, 0, 12)
            root.addView(this)
        }
        fun field(hintText: String, secret: Boolean = false): EditText = EditText(this).apply {
            hint = hintText; setSingleLine(true); setTextColor(Color.WHITE)
            setHintTextColor(Color.LTGRAY)
            if (secret) inputType = InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_VARIATION_PASSWORD
            root.addView(this)
        }
        label("RADIONETTE", 29f).gravity = Gravity.CENTER
        label("Fjernkontroll på lokalnettet")
        address = field("Adresse og port, f.eks. 192.168.1.20:8765")
        fingerprint = field("Sertifikatets SHA-256-fingeravtrykk")
        token = field("Tilgangsnøkkel", true)
        val connect = Button(this).apply { text = "Koble til"; root.addView(this) }
        status = label("Ikke tilkoblet")
        title = label("Ingen aktiv lydkilde", 20f)
        volumeLabel = label("Volum")
        volume = SeekBar(this).apply { max = 100; isEnabled = false; root.addView(this) }
        play = Button(this).apply { text = "Spill / pause"; isEnabled = false; root.addView(this) }
        label("Nettradio")
        stations = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; root.addView(this) }
        connect.setOnClickListener {
            connected = false
            refresh()
        }
        play.setOnClickListener { send("toggle") }
        volume.setOnSeekBarChangeListener(object : SeekBar.OnSeekBarChangeListener {
            override fun onProgressChanged(bar: SeekBar, value: Int, fromUser: Boolean) {
                if (fromUser) volumeLabel.text = "Volum: $value %"
            }
            override fun onStartTrackingTouch(bar: SeekBar) {}
            override fun onStopTrackingTouch(bar: SeekBar) { send("volume", bar.progress) }
        })
        handler.postDelayed(object : Runnable {
            override fun run() {
                if (connected) refresh()
                handler.postDelayed(this, 3000)
            }
        }, 3000)
    }

    private fun refresh() = request(null)
    private fun send(action: String, value: Int? = null) {
        val data = JSONObject().put("action", action)
        if (value != null) data.put("value", value)
        request(data)
    }

    private fun request(body: JSONObject?) {
        if (pending > 0 && body == null) return
        val host = address.text.toString().trim()
        val pin = fingerprint.text.toString().replace(":", "").replace(" ", "").lowercase()
        val access = token.text.toString().trim()
        if (!host.matches(Regex("[A-Za-z0-9.-]+:[0-9]{1,5}")) ||
            !pin.matches(Regex("[0-9a-f]{64}")) || access.length < 32) {
            status.text = "Fyll inn adresse:port, SHA-256-fingeravtrykk og tilgangsnøkkel."
            return
        }
        pending += 1
        worker.execute {
            try {
                val trust = object : X509TrustManager {
                    override fun getAcceptedIssuers(): Array<X509Certificate> = emptyArray()
                    override fun checkClientTrusted(chain: Array<X509Certificate>, authType: String) {
                        throw java.security.cert.CertificateException("Client certificates unsupported")
                    }
                    override fun checkServerTrusted(chain: Array<X509Certificate>, authType: String) {
                        if (chain.isEmpty()) throw java.security.cert.CertificateException("Empty chain")
                        chain[0].checkValidity()
                        val hash = MessageDigest.getInstance("SHA-256").digest(chain[0].encoded)
                            .joinToString("") { "%02x".format(it.toInt() and 0xff) }
                        if (hash != pin) throw java.security.cert.CertificateException("Wrong certificate")
                    }
                }
                val context = SSLContext.getInstance("TLS")
                context.init(null, arrayOf(trust), null)
                val conn = URL("https://$host" + if (body == null) "/v1/state" else "/v1/command")
                    .openConnection() as HttpsURLConnection
                try {
                    conn.sslSocketFactory = context.socketFactory
                    conn.hostnameVerifier = javax.net.ssl.HostnameVerifier { _, _ -> true }
                    conn.connectTimeout = 5000; conn.readTimeout = 7000
                    conn.setRequestProperty("Authorization", "Bearer $access")
                    conn.setRequestProperty("Connection", "close")
                    if (body != null) {
                        conn.requestMethod = "POST"; conn.doOutput = true
                        conn.setRequestProperty("Content-Type", "application/json")
                        conn.outputStream.use { it.write(body.toString().toByteArray(Charsets.UTF_8)) }
                    }
                    if (conn.responseCode != 200) throw IllegalStateException("HTTP " + conn.responseCode)
                    val result = JSONObject(conn.inputStream.bufferedReader().use { it.readText() })
                    runOnUiThread { connected = true; render(result) }
                } finally { conn.disconnect() }
            } catch (e: Exception) {
                runOnUiThread {
                    connected = false; volume.isEnabled = false; play.isEnabled = false
                    stations.removeAllViews()
                    status.text = "Ingen forbindelse. Kontroller adresse, sertifikat og nøkkel."
                }
            } finally { runOnUiThread { pending -= 1 } }
        }
    }

    private fun render(data: JSONObject) {
        status.text = "Tilkoblet · " + data.getString("audioStatus")
        title.text = data.getString("title").ifEmpty { "Ingen aktiv lydkilde" }
        volumeLabel.text = "Volum: " + data.getInt("volume") + " %"
        volume.progress = data.getInt("volume")
        volume.isEnabled = true; play.isEnabled = true
        play.text = if (data.getBoolean("playing")) "Pause" else "Spill"
        stations.removeAllViews()
        val items = data.getJSONArray("stations")
        for (i in 0 until items.length()) {
            val name = items.getString(i)
            stations.addView(Button(this).apply {
                text = (if (data.getInt("station") == i) "●  " else "") + name
                setOnClickListener { send("station", i) }
            })
        }
    }

    override fun onDestroy() {
        connected = false
        handler.removeCallbacksAndMessages(null)
        worker.shutdownNow()
        super.onDestroy()
    }
}
