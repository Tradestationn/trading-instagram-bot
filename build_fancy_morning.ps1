$b64 = [System.IO.File]::ReadAllText("C:\Users\ADMIN\.gemini\antigravity\scratch\instagram-trading-automation\assets\header_bull.b64")

$html = @"
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<style>
  @import url('https://fonts.googleapis.com/css2?family=Montserrat:ital,wght@0,600;0,700;0,800;0,900;1,900&display=swap');
  
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    width: 1080px;
    height: 1350px;
    background: #04070a;
    color: #ffffff;
    font-family: 'Montserrat', sans-serif;
    padding: 18px 22px;
    position: relative;
    overflow: hidden;
  }

  /* Outer Glowing Frame */
  .canvas-frame {
    width: 100%;
    height: 100%;
    border: 3.5px solid #ffcc00;
    border-radius: 20px;
    box-shadow: 0 0 25px rgba(255, 204, 0, 0.45), inset 0 0 15px rgba(255, 204, 0, 0.2);
    padding: 16px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    background: #06090e;
    position: relative;
  }

  /* Header Media */
  .header-media {
    position: relative;
    width: 100%;
    height: 250px;
    border-radius: 14px;
    overflow: hidden;
    margin-bottom: 8px;
  }
  .header-media img {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }
  .header-overlay {
    position: absolute;
    top: 0; left: 0; right: 0; bottom: 0;
    background: linear-gradient(180deg, rgba(0,0,0,0.1) 0%, rgba(6,9,14,0.7) 80%, #06090e 100%);
  }

  .brand-badge {
    position: absolute;
    top: 14px;
    left: 14px;
    background: rgba(0, 0, 0, 0.75);
    border: 2px solid #ffd700;
    backdrop-filter: blur(8px);
    border-radius: 12px;
    padding: 6px 14px;
    display: flex;
    align-items: center;
    gap: 10px;
  }
  .brand-badge h2 { font-size: 22px; font-weight: 900; color: #fff; }
  .brand-badge p { font-size: 9px; font-weight: 800; color: #ffd700; letter-spacing: 2px; }

  .calendar-badge {
    position: absolute;
    top: 14px;
    right: 14px;
    background: linear-gradient(135deg, #ffcc00, #ff9100);
    color: #000;
    padding: 6px 16px;
    border-radius: 12px;
    font-weight: 900;
    font-size: 15px;
    text-align: right;
    box-shadow: 0 4px 15px rgba(0,0,0,0.5);
    line-height: 1.2;
  }

  /* Morning Outlook Banner */
  .main-hero-bar {
    background: linear-gradient(90deg, #ffb703 0%, #ffd000 50%, #ffb703 100%);
    border-radius: 14px;
    padding: 8px 20px;
    text-align: center;
    box-shadow: 0 4px 18px rgba(255, 204, 0, 0.4);
    margin-bottom: 10px;
  }
  .main-hero-title {
    color: #000;
    font-size: 38px;
    font-weight: 900;
    font-style: italic;
    letter-spacing: 1.5px;
    text-transform: uppercase;
  }
  .main-hero-sub {
    color: #000;
    font-size: 14px;
    font-weight: 900;
    font-style: italic;
    letter-spacing: 0.5px;
  }

  .grid-2 {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
    margin-bottom: 10px;
  }

  /* Cards */
  .gold-panel {
    background: #090e16;
    border: 2px solid #ffcc00;
    border-radius: 12px;
    padding: 10px 14px;
    box-shadow: 0 0 12px rgba(255, 204, 0, 0.15);
  }
  .panel-hdr {
    font-size: 15px;
    font-weight: 900;
    color: #ffcc00;
    text-transform: uppercase;
    display: flex;
    align-items: center;
    gap: 6px;
    border-bottom: 1.5px solid rgba(255, 204, 0, 0.25);
    padding-bottom: 4px;
    margin-bottom: 8px;
  }

  .d-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 16px;
    font-weight: 800;
    margin-bottom: 6px;
  }
  .d-row:last-child { margin-bottom: 0; }
  .d-lbl { color: #fff; }
  .d-green { color: #00e676; font-weight: 900; }
  .d-red { color: #ff3d00; font-weight: 900; }

  /* Gift Nifty Specific */
  .gift-center {
    text-align: center;
    padding: 2px 0;
  }
  .gift-val {
    font-size: 32px;
    font-weight: 900;
    color: #fff;
    letter-spacing: 1px;
  }
  .gift-sub {
    font-size: 17px;
    font-weight: 900;
    margin-top: 2px;
  }
  .gift-alert {
    display: inline-block;
    background: #ffab00;
    color: #000;
    font-size: 13px;
    font-weight: 900;
    padding: 3px 12px;
    border-radius: 8px;
    margin-top: 5px;
  }

  /* FII DII Blocks */
  .fii-box-row {
    display: flex;
    gap: 8px;
    margin-top: 4px;
  }
  .fii-badge {
    flex: 1;
    text-align: center;
    padding: 6px;
    border-radius: 8px;
    font-size: 12px;
    font-weight: 900;
  }
  .fii-bg-green { background: #00873e; color: #fff; }
  .dii-bg-red { background: #b71c1c; color: #fff; }
  .fii-num { font-size: 15px; font-weight: 900; margin-top: 2px; }

  /* Key Levels Section */
  .snr-row-2 {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
  }
  .snr-pill-box {
    border-radius: 8px;
    overflow: hidden;
    text-align: center;
  }
  .snr-pill-hdr-green { background: #00873e; color: #fff; font-size: 13px; font-weight: 900; padding: 3px; }
  .snr-pill-hdr-red { background: #b71c1c; color: #fff; font-size: 13px; font-weight: 900; padding: 3px; }
  .snr-pill-body { background: #0c121c; padding: 6px; font-size: 15px; font-weight: 900; color: #fff; line-height: 1.3; }

  /* Trading Plan */
  .plan-strip {
    background: #090e16;
    border: 2px solid #ffcc00;
    border-radius: 12px;
    padding: 10px 14px;
    margin-bottom: 10px;
  }
  .plan-cols {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
    margin-top: 6px;
  }
  .plan-box-bear {
    background: #190909;
    border: 1.5px solid #ff1744;
    border-radius: 8px;
    padding: 6px 10px;
    font-size: 13px;
    font-weight: 800;
  }
  .plan-box-bull {
    background: #07150c;
    border: 1.5px solid #00c853;
    border-radius: 8px;
    padding: 6px 10px;
    font-size: 13px;
    font-weight: 800;
  }

  /* Footer */
  .footer-banner {
    background: #090e16;
    border: 1.5px solid #ffcc00;
    border-radius: 10px;
    padding: 8px 16px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-weight: 900;
    font-size: 15px;
    color: #ffcc00;
  }
</style>
</head>
<body>

  <div class="canvas-frame">

    <!-- Top 3D Header -->
    <div class="header-media">
      <img src="data:image/jpeg;base64,$b64" alt="3D Bull">
      <div class="header-overlay"></div>
      
      <div class="brand-badge">
        <span style="font-size: 24px;">📈</span>
        <div>
          <h2>@tradestationn</h2>
          <p>TRADE • ANALYSE • GROW</p>
        </div>
      </div>

      <div class="calendar-badge">
        📅 16 NOV 2026<br>MONDAY
      </div>
    </div>

    <!-- Morning Market Outlook Banner -->
    <div class="main-hero-bar">
      <div class="main-hero-title">MORNING MARKET OUTLOOK</div>
      <div class="main-hero-sub">Stay Alert. Trade Smart.</div>
    </div>

    <!-- Row 1: Closing & Gift Nifty -->
    <div class="grid-2">
      <div class="gold-panel">
        <div class="panel-hdr">📊 PREVIOUS MARKET CLOSING</div>
        <div class="d-row">
          <span class="d-lbl">NIFTY 50:</span>
          <span class="d-green">25,144.30 ▲ +2.40%</span>
        </div>
        <div class="d-row">
          <span class="d-lbl">SENSEX:</span>
          <span class="d-green">81,106.65 ▲ +2.60%</span>
        </div>
        <div class="d-row">
          <span class="d-lbl">INDIA VIX:</span>
          <span class="d-green">14.42 ▲ +2.6%</span>
        </div>
      </div>

      <div class="gold-panel">
        <div class="panel-hdr">🌐 GIFT NIFTY - EARLY INDICATION</div>
        <div class="gift-center">
          <div class="gift-val">25,215.50</div>
          <div class="gift-sub d-green">▲ +71.20 Points</div>
          <div class="gift-alert">⚠️ GAP-UP LIKELY TODAY</div>
        </div>
      </div>
    </div>

    <!-- Row 2: Global Cues & FII DII -->
    <div class="grid-2">
      <div class="gold-panel">
        <div class="panel-hdr">🌍 GLOBAL MARKET CUES</div>
        <div class="d-row">
          <span class="d-lbl">🇺🇸 US Markets</span>
          <span class="d-green">+0.48% ▲</span>
        </div>
        <div class="d-row">
          <span class="d-lbl">🇯🇵 Japan Nikkei</span>
          <span class="d-green">+0.62% ▲</span>
        </div>
        <div class="d-row">
          <span class="d-lbl">🛢️ Crude Oil (Brent)</span>
          <span style="color:#fff; font-weight:900;">$74.20</span>
        </div>
      </div>

      <div class="gold-panel">
        <div class="panel-hdr">👥 FII - DII ACTIVITY</div>
        <div class="fii-box-row">
          <div class="fii-badge fii-bg-green">
            FII (BUY)<br>
            <div class="fii-num">+₹14,974 Cr</div>
          </div>
          <div class="fii-badge dii-bg-red">
            DII (SELL)<br>
            <div class="fii-num">-₹10,444 Cr</div>
          </div>
        </div>
        <div style="font-size: 13px; color: #ffd700; margin-top: 8px; font-weight: 800; text-align: center;">
          📈 FIIs' strong buying supports the market
        </div>
      </div>
    </div>

    <!-- Row 3: Key Levels (Nifty 50 & Bank Nifty) -->
    <div class="grid-2">
      <div class="gold-panel">
        <div class="panel-hdr">🎯 NIFTY 50 KEY LEVELS</div>
        <div class="snr-row-2">
          <div class="snr-pill-box">
            <div class="snr-pill-hdr-green">SUPPORT</div>
            <div class="snr-pill-body">25,050<br>24,950<br>24,850</div>
          </div>
          <div class="snr-pill-box">
            <div class="snr-pill-hdr-red">RESISTANCE</div>
            <div class="snr-pill-body">25,250<br>25,350<br>25,450</div>
          </div>
        </div>
      </div>

      <div class="gold-panel">
        <div class="panel-hdr">🏦 BANK NIFTY</div>
        <div class="snr-row-2">
          <div class="snr-pill-box">
            <div class="snr-pill-hdr-green">SUPPORT</div>
            <div class="snr-pill-body">51,400<br>51,000</div>
          </div>
          <div class="snr-pill-box">
            <div class="snr-pill-hdr-red">RESISTANCE</div>
            <div class="snr-pill-body">52,200<br>52,600</div>
          </div>
        </div>
      </div>
    </div>

    <!-- Row 4: Trading Plan -->
    <div class="plan-strip">
      <div class="panel-hdr" style="margin-bottom: 4px;">💡 TODAY'S TRADING PLAN</div>
      <div class="plan-cols">
        <div class="plan-box-bear">
          <span style="color: #ff3d00;">BEARISH SCENARIO:</span><br>
          Below 25,050 → 24,950 - 24,850
        </div>
        <div class="plan-box-bull">
          <span style="color: #00e676;">RECOVERY SCENARIO:</span><br>
          Above 25,200 → 25,300 - 25,400
        </div>
      </div>
    </div>

    <!-- Footer -->
    <div class="footer-banner">
      <div>📊 Follow @tradestationn for daily market updates</div>
      <div style="color: #ffd700;">Watch Support & Trade with Discipline 📌</div>
    </div>

  </div>

</body>
</html>
"@

[System.IO.File]::WriteAllText("C:\Users\ADMIN\.gemini\antigravity\scratch\instagram-trading-automation\fancy_morning.html", $html)
