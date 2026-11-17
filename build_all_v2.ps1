$b64 = [System.IO.File]::ReadAllText("C:\Users\ADMIN\.gemini\antigravity\scratch\instagram-trading-automation\assets\header_bull.b64")

# ==========================================
# 1. POST MARKET REPORT V2
# ==========================================
$postmarket_html = @"
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<style>
  @import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Montserrat:ital,wght@0,700;0,800;0,900;1,800;1,900&family=Poppins:wght@700;800;900&family=Russo+One&display=swap');
  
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

  .canvas-frame {
    width: 100%;
    height: 100%;
    border: 4px solid #ffcc00;
    border-radius: 20px;
    box-shadow: 0 0 30px rgba(255, 204, 0, 0.5), inset 0 0 20px rgba(255, 204, 0, 0.2);
    padding: 16px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    background: #06090e;
    position: relative;
  }

  .header-media {
    position: relative;
    width: 100%;
    height: 260px;
    border-radius: 14px;
    overflow: hidden;
    margin-bottom: 8px;
  }
  .header-media img { width: 100%; height: 100%; object-fit: cover; }
  .header-overlay {
    position: absolute; top: 0; left: 0; right: 0; bottom: 0;
    background: linear-gradient(180deg, rgba(0,0,0,0.1) 0%, rgba(6,9,14,0.7) 80%, #06090e 100%);
  }

  .brand-badge {
    position: absolute; top: 14px; left: 14px;
    background: rgba(0, 0, 0, 0.85);
    border: 2.5px solid #ffd700;
    backdrop-filter: blur(8px);
    border-radius: 14px;
    padding: 8px 16px;
    display: flex; align-items: center; gap: 12px;
  }
  .brand-badge h2 { font-size: 26px; font-weight: 900; color: #fff; letter-spacing: -0.5px; }
  .brand-badge p { font-size: 11px; font-weight: 900; color: #ffd700; letter-spacing: 2.5px; }

  /* Bigger, Prominent Date Badge */
  .calendar-badge {
    position: absolute; top: 14px; right: 14px;
    background: linear-gradient(135deg, #ffcc00, #ff8c00);
    color: #000;
    padding: 10px 22px;
    border-radius: 14px;
    text-align: right;
    box-shadow: 0 4px 20px rgba(0,0,0,0.7);
    line-height: 1.25;
  }
  .cal-date { font-size: 22px; font-weight: 900; letter-spacing: 0.5px; }
  .cal-day { font-size: 18px; font-weight: 900; letter-spacing: 1.5px; }

  /* Giant Yellow Banner */
  .main-hero-bar {
    background: linear-gradient(90deg, #ffb703 0%, #ffd000 50%, #ffb703 100%);
    border-radius: 14px;
    padding: 10px 20px;
    text-align: center;
    box-shadow: 0 4px 20px rgba(255, 204, 0, 0.45);
    margin-bottom: 10px;
  }
  .main-hero-title {
    color: #000;
    font-size: 46px;
    font-weight: 900;
    font-style: italic;
    letter-spacing: 2px;
    text-transform: uppercase;
  }

  /* Market Closing */
  .closing-card {
    background: #090e16;
    border: 3px solid #ffcc00;
    border-radius: 14px;
    padding: 12px 20px;
    box-shadow: 0 0 18px rgba(255, 204, 0, 0.25);
    margin-bottom: 10px;
  }
  .closing-title {
    text-align: center;
    font-size: 24px;
    font-weight: 900;
    color: #ffcc00;
    letter-spacing: 1.5px;
    margin-bottom: 10px;
    text-transform: uppercase;
  }
  .closing-rows {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px 35px;
  }
  .c-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 20px;
    font-weight: 900;
  }
  .c-lbl { color: #ffffff; }
  .c-green { color: #00e676; font-size: 21px; font-weight: 900; text-shadow: 0 0 10px rgba(0, 230, 118, 0.3); }
  .c-red { color: #ff3d00; font-size: 21px; font-weight: 900; text-shadow: 0 0 10px rgba(255, 61, 0, 0.3); }

  /* Support & Resistance */
  .snr-card { margin-bottom: 10px; }
  .snr-header-pill {
    background: linear-gradient(90deg, #ffb703, #ffd000);
    color: #000;
    text-align: center;
    padding: 7px;
    font-size: 20px;
    font-weight: 900;
    border-radius: 10px;
    margin-bottom: 8px;
    text-transform: uppercase;
    letter-spacing: 1.5px;
  }
  .snr-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
  }
  .sup-block {
    background: #07150c;
    border: 2.5px solid #00c853;
    border-radius: 10px;
    overflow: hidden;
  }
  .sup-pill {
    background: #00873e;
    color: #fff;
    text-align: center;
    font-size: 17px;
    font-weight: 900;
    padding: 5px;
    text-transform: uppercase;
    letter-spacing: 1px;
  }
  .sup-nums {
    padding: 10px;
    text-align: center;
    font-size: 24px;
    font-weight: 900;
    color: #fff;
    letter-spacing: 1px;
  }

  .res-block {
    background: #190909;
    border: 2.5px solid #ff1744;
    border-radius: 10px;
    overflow: hidden;
  }
  .res-pill {
    background: #b71c1c;
    color: #fff;
    text-align: center;
    font-size: 17px;
    font-weight: 900;
    padding: 5px;
    text-transform: uppercase;
    letter-spacing: 1px;
  }
  .res-nums {
    padding: 10px;
    text-align: center;
    font-size: 24px;
    font-weight: 900;
    color: #fff;
    letter-spacing: 1px;
  }

  /* 2-Column Boxes */
  .split-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
    margin-bottom: 10px;
  }

  .pill-green-hdr {
    background: linear-gradient(90deg, #00b0ff, #00e676);
    color: #000;
    font-size: 18px;
    font-weight: 900;
    padding: 7px 14px;
    border-radius: 10px 10px 0 0;
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }
  .pill-green-body {
    background: #07150c;
    border: 2px solid #00e676;
    border-top: none;
    border-radius: 0 0 10px 10px;
    padding: 10px 16px;
  }

  .pill-red-hdr {
    background: linear-gradient(90deg, #d50000, #ff1744);
    color: #fff;
    font-size: 18px;
    font-weight: 900;
    padding: 7px 14px;
    border-radius: 10px 10px 0 0;
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }
  .pill-red-body {
    background: #190909;
    border: 2px solid #ff1744;
    border-top: none;
    border-radius: 0 0 10px 10px;
    padding: 10px 16px;
  }

  .pill-gold-hdr {
    background: linear-gradient(90deg, #ff9100, #ffd700);
    color: #000;
    font-size: 18px;
    font-weight: 900;
    padding: 7px 14px;
    border-radius: 10px 10px 0 0;
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }
  .pill-gold-body {
    background: #141108;
    border: 2px solid #ffd700;
    border-top: none;
    border-radius: 0 0 10px 10px;
    padding: 10px 16px;
  }

  .item-line {
    display: flex;
    justify-content: space-between;
    font-size: 18px;
    font-weight: 900;
    margin-bottom: 5px;
  }
  .item-line:last-child { margin-bottom: 0; }
  .it-name { color: #ffffff; }
  .it-green { color: #00e676; font-weight: 900; }
  .it-red { color: #ff3d00; font-weight: 900; }

  /* Bottom Row */
  .bottom-split {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
    margin-bottom: 8px;
  }
  .fii-panel {
    background: #090e16;
    border: 2.5px solid #ffcc00;
    border-radius: 10px;
    padding: 10px 16px;
  }
  .fii-hdr { font-size: 17px; font-weight: 900; color: #ffcc00; text-transform: uppercase; margin-bottom: 4px; }
  .fii-data { font-size: 17px; font-weight: 900; color: #ffffff; line-height: 1.35; }

  .takeaway-panel {
    background: #090e16;
    border: 2.5px solid #ffcc00;
    border-radius: 10px;
    padding: 10px 16px;
  }
  .takeaway-hdr { font-size: 17px; font-weight: 900; color: #ffcc00; text-transform: uppercase; margin-bottom: 4px; }
  .takeaway-text { font-size: 15px; font-weight: 800; color: #e0e0e0; line-height: 1.35; }

  /* Footer */
  .footer-banner {
    background: #090e16;
    border: 2px solid #ffcc00;
    border-radius: 10px;
    padding: 10px 20px;
    display: flex; justify-content: space-between; align-items: center;
    font-weight: 900; font-size: 17px; color: #ffcc00;
  }
</style>
</head>
<body>

  <div class="canvas-frame">

    <div class="header-media">
      <img src="data:image/jpeg;base64,$b64" alt="3D Bull">
      <div class="header-overlay"></div>
      
      <div class="brand-badge">
        <span style="font-size: 28px;">📈</span>
        <div>
          <h2>@tradestationn</h2>
          <p>TRADE • ANALYSE • GROW</p>
        </div>
      </div>

      <div class="calendar-badge">
        <div class="cal-date">📅 16 NOV 2026</div>
        <div class="cal-day">MONDAY</div>
      </div>
    </div>

    <div class="main-hero-bar">
      <div class="main-hero-title">POST MARKET REPORT</div>
    </div>

    <!-- Market Closing -->
    <div class="closing-card">
      <div class="closing-title">📊 MARKET CLOSING SUMMARY</div>
      <div class="closing-rows">
        <div class="c-row">
          <span class="c-lbl">NIFTY 50:</span>
          <span class="c-green">25,144.30 ▲ +58.25 (+0.23%)</span>
        </div>
        <div class="c-row">
          <span class="c-lbl">SENSEX:</span>
          <span class="c-green">81,106.65 ▲ +107.25 (+0.13%)</span>
        </div>
        <div class="c-row">
          <span class="c-lbl">BANK NIFTY:</span>
          <span class="c-green">51,741.25 ▲ +490.60 (+0.96%)</span>
        </div>
        <div class="c-row">
          <span class="c-lbl">INDIA VIX:</span>
          <span class="c-green">14.42 ▼ -0.45 (-3.02%)</span>
        </div>
      </div>
    </div>

    <!-- Support & Resistance -->
    <div class="snr-card">
      <div class="snr-header-pill">NIFTY SUPPORT & RESISTANCE</div>
      <div class="snr-grid">
        <div class="sup-block">
          <div class="sup-pill">SUPPORT</div>
          <div class="sup-nums">25,050 | 24,950 | 24,850</div>
        </div>
        <div class="res-block">
          <div class="res-pill">RESISTANCE</div>
          <div class="res-nums">25,250 | 25,350 | 25,450</div>
        </div>
      </div>
    </div>

    <!-- Sectors -->
    <div class="split-grid">
      <div>
        <div class="pill-green-hdr">▲ TOP PERFORMERS</div>
        <div class="pill-green-body">
          <div class="item-line">
            <span class="it-name">• Nifty PSU Bank</span>
            <span class="it-green">+3.73%</span>
          </div>
          <div class="item-line">
            <span class="it-name">• Nifty Pharma</span>
            <span class="it-green">+1.65%</span>
          </div>
          <div class="item-line">
            <span class="it-name">• Nifty Realty</span>
            <span class="it-green">+0.77%</span>
          </div>
        </div>
      </div>

      <div>
        <div class="pill-red-hdr">▼ WEAK SECTORS</div>
        <div class="pill-red-body">
          <div class="item-line">
            <span class="it-name">• Nifty IT</span>
            <span class="it-red">-1.22%</span>
          </div>
          <div class="item-line">
            <span class="it-name">• Nifty Metal</span>
            <span class="it-red">-0.46%</span>
          </div>
          <div class="item-line">
            <span class="it-name">• Nifty FMCG</span>
            <span class="it-red">-0.15%</span>
          </div>
        </div>
      </div>
    </div>

    <!-- Stocks -->
    <div class="split-grid">
      <div>
        <div class="pill-gold-hdr">🏆 TOP NIFTY 50 GAINERS</div>
        <div class="pill-gold-body">
          <div class="item-line">
            <span class="it-name">• SBI</span>
            <span class="it-green">+2.56%</span>
          </div>
          <div class="item-line">
            <span class="it-name">• Trent</span>
            <span class="it-green">+2.02%</span>
          </div>
          <div class="item-line">
            <span class="it-name">• Nestle India</span>
            <span class="it-green">+1.91%</span>
          </div>
        </div>
      </div>

      <div>
        <div class="pill-red-hdr">🔻 TOP NIFTY 50 LOSERS</div>
        <div class="pill-red-body">
          <div class="item-line">
            <span class="it-name">• Tata Steel</span>
            <span class="it-red">-2.81%</span>
          </div>
          <div class="item-line">
            <span class="it-name">• HCL Tech</span>
            <span class="it-red">-2.43%</span>
          </div>
          <div class="item-line">
            <span class="it-name">• UltraTech Cement</span>
            <span class="it-red">-1.79%</span>
          </div>
        </div>
      </div>
    </div>

    <!-- Bottom FII/DII -->
    <div class="bottom-split">
      <div class="fii-panel">
        <div class="fii-hdr">🪙 FII - DII ACTIVITY</div>
        <div class="fii-data">
          FII: +7,212 Cr | DII: -7,173 Cr<br>
          <span style="color: #00e676; font-size: 18px;">Net Flow: +39.69 Cr</span>
        </div>
      </div>

      <div class="takeaway-panel">
        <div class="takeaway-hdr">⚡ MARKET TAKEAWAY</div>
        <div class="takeaway-text">
          NIFTY firmly above 25,100; PSU Banks & Pharma leading the rally.
        </div>
      </div>
    </div>

    <div class="footer-banner">
      <div>📊 Follow @tradestationn for daily market updates</div>
      <div style="color: #ffd700;">Save for Tomorrow 📌</div>
    </div>

  </div>

</body>
</html>
"@
[System.IO.File]::WriteAllText("C:\Users\ADMIN\.gemini\antigravity\scratch\instagram-trading-automation\fancy_postmarket_v2.html", $postmarket_html)

# ==========================================
# 2. MORNING MARKET OUTLOOK V2
# ==========================================
$morning_html = @"
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<style>
  @import url('https://fonts.googleapis.com/css2?family=Montserrat:ital,wght@0,700;0,800;0,900;1,800;1,900&display=swap');
  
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

  .canvas-frame {
    width: 100%;
    height: 100%;
    border: 4px solid #ffcc00;
    border-radius: 20px;
    box-shadow: 0 0 30px rgba(255, 204, 0, 0.5), inset 0 0 20px rgba(255, 204, 0, 0.2);
    padding: 16px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    background: #06090e;
    position: relative;
  }

  .header-media {
    position: relative;
    width: 100%;
    height: 250px;
    border-radius: 14px;
    overflow: hidden;
    margin-bottom: 8px;
  }
  .header-media img { width: 100%; height: 100%; object-fit: cover; }
  .header-overlay {
    position: absolute; top: 0; left: 0; right: 0; bottom: 0;
    background: linear-gradient(180deg, rgba(0,0,0,0.1) 0%, rgba(6,9,14,0.7) 80%, #06090e 100%);
  }

  .brand-badge {
    position: absolute; top: 14px; left: 14px;
    background: rgba(0, 0, 0, 0.85);
    border: 2.5px solid #ffd700;
    backdrop-filter: blur(8px);
    border-radius: 14px;
    padding: 8px 16px;
    display: flex; align-items: center; gap: 12px;
  }
  .brand-badge h2 { font-size: 26px; font-weight: 900; color: #fff; }
  .brand-badge p { font-size: 11px; font-weight: 900; color: #ffd700; letter-spacing: 2.5px; }

  .calendar-badge {
    position: absolute; top: 14px; right: 14px;
    background: linear-gradient(135deg, #ffcc00, #ff8c00);
    color: #000;
    padding: 10px 22px;
    border-radius: 14px;
    text-align: right;
    box-shadow: 0 4px 20px rgba(0,0,0,0.7);
    line-height: 1.25;
  }
  .cal-date { font-size: 22px; font-weight: 900; letter-spacing: 0.5px; }
  .cal-day { font-size: 18px; font-weight: 900; letter-spacing: 1.5px; }

  .main-hero-bar {
    background: linear-gradient(90deg, #ffb703 0%, #ffd000 50%, #ffb703 100%);
    border-radius: 14px;
    padding: 10px 20px;
    text-align: center;
    box-shadow: 0 4px 20px rgba(255, 204, 0, 0.45);
    margin-bottom: 10px;
  }
  .main-hero-title {
    color: #000;
    font-size: 42px;
    font-weight: 900;
    font-style: italic;
    letter-spacing: 1.5px;
    text-transform: uppercase;
  }
  .main-hero-sub { color: #000; font-size: 16px; font-weight: 900; font-style: italic; }

  .grid-2 {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
    margin-bottom: 10px;
  }

  .gold-panel {
    background: #090e16;
    border: 2.5px solid #ffcc00;
    border-radius: 12px;
    padding: 12px 16px;
    box-shadow: 0 0 15px rgba(255, 204, 0, 0.2);
  }
  .panel-hdr {
    font-size: 17px;
    font-weight: 900;
    color: #ffcc00;
    text-transform: uppercase;
    display: flex; align-items: center; gap: 8px;
    border-bottom: 1.5px solid rgba(255, 204, 0, 0.25);
    padding-bottom: 5px; margin-bottom: 8px;
  }

  .d-row {
    display: flex; justify-content: space-between; align-items: center;
    font-size: 18px; font-weight: 900; margin-bottom: 6px;
  }
  .d-row:last-child { margin-bottom: 0; }
  .d-lbl { color: #fff; }
  .d-green { color: #00e676; font-size: 19px; font-weight: 900; }
  .d-red { color: #ff3d00; font-size: 19px; font-weight: 900; }

  .gift-center { text-align: center; padding: 4px 0; }
  .gift-val { font-size: 36px; font-weight: 900; color: #fff; letter-spacing: 1px; }
  .gift-sub { font-size: 19px; font-weight: 900; margin-top: 2px; }
  .gift-alert {
    display: inline-block; background: #ffab00; color: #000;
    font-size: 15px; font-weight: 900; padding: 4px 14px; border-radius: 8px; margin-top: 6px;
  }

  .fii-box-row { display: flex; gap: 10px; margin-top: 6px; }
  .fii-badge { flex: 1; text-align: center; padding: 8px; border-radius: 8px; font-size: 14px; font-weight: 900; }
  .fii-bg-green { background: #00873e; color: #fff; }
  .dii-bg-red { background: #b71c1c; color: #fff; }
  .fii-num { font-size: 18px; font-weight: 900; margin-top: 2px; }

  .snr-row-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
  .snr-pill-box { border-radius: 8px; overflow: hidden; text-align: center; }
  .snr-pill-hdr-green { background: #00873e; color: #fff; font-size: 15px; font-weight: 900; padding: 5px; }
  .snr-pill-hdr-red { background: #b71c1c; color: #fff; font-size: 15px; font-weight: 900; padding: 5px; }
  .snr-pill-body { background: #0c121c; padding: 8px; font-size: 18px; font-weight: 900; color: #fff; line-height: 1.35; }

  .plan-strip {
    background: #090e16;
    border: 2.5px solid #ffcc00;
    border-radius: 12px;
    padding: 10px 16px;
    margin-bottom: 10px;
  }
  .plan-cols { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin-top: 6px; }
  .plan-box-bear { background: #190909; border: 2px solid #ff1744; border-radius: 8px; padding: 8px 12px; font-size: 15px; font-weight: 900; }
  .plan-box-bull { background: #07150c; border: 2px solid #00c853; border-radius: 8px; padding: 8px 12px; font-size: 15px; font-weight: 900; }

  .footer-banner {
    background: #090e16;
    border: 2px solid #ffcc00;
    border-radius: 10px;
    padding: 10px 20px;
    display: flex; justify-content: space-between; align-items: center;
    font-weight: 900; font-size: 17px; color: #ffcc00;
  }
</style>
</head>
<body>

  <div class="canvas-frame">

    <div class="header-media">
      <img src="data:image/jpeg;base64,$b64" alt="3D Bull">
      <div class="header-overlay"></div>
      
      <div class="brand-badge">
        <span style="font-size: 28px;">📈</span>
        <div>
          <h2>@tradestationn</h2>
          <p>TRADE • ANALYSE • GROW</p>
        </div>
      </div>

      <div class="calendar-badge">
        <div class="cal-date">📅 16 NOV 2026</div>
        <div class="cal-day">MONDAY</div>
      </div>
    </div>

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
        <div style="font-size: 14px; color: #ffd700; margin-top: 8px; font-weight: 900; text-align: center;">
          📈 FIIs' strong buying supports the market
        </div>
      </div>
    </div>

    <!-- Row 3: Key Levels -->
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
[System.IO.File]::WriteAllText("C:\Users\ADMIN\.gemini\antigravity\scratch\instagram-trading-automation\fancy_morning_v2.html", $morning_html)

# ==========================================
# 3. TRADING QUIZ V2 (Same Theme, Massive Text)
# ==========================================
$quiz_html = @"
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<style>
  @import url('https://fonts.googleapis.com/css2?family=Montserrat:ital,wght@0,700;0,800;0,900;1,800;1,900&display=swap');
  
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

  .canvas-frame {
    width: 100%;
    height: 100%;
    border: 4px solid #ffcc00;
    border-radius: 20px;
    box-shadow: 0 0 30px rgba(255, 204, 0, 0.5), inset 0 0 20px rgba(255, 204, 0, 0.2);
    padding: 16px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    background: #06090e;
    position: relative;
  }

  .header-media {
    position: relative;
    width: 100%;
    height: 230px;
    border-radius: 14px;
    overflow: hidden;
    margin-bottom: 8px;
  }
  .header-media img { width: 100%; height: 100%; object-fit: cover; }
  .header-overlay {
    position: absolute; top: 0; left: 0; right: 0; bottom: 0;
    background: linear-gradient(180deg, rgba(0,0,0,0.1) 0%, rgba(6,9,14,0.7) 80%, #06090e 100%);
  }

  .brand-badge {
    position: absolute; top: 14px; left: 14px;
    background: rgba(0, 0, 0, 0.85);
    border: 2.5px solid #ffd700;
    backdrop-filter: blur(8px);
    border-radius: 14px;
    padding: 8px 16px;
    display: flex; align-items: center; gap: 12px;
  }
  .brand-badge h2 { font-size: 26px; font-weight: 900; color: #fff; }
  .brand-badge p { font-size: 11px; font-weight: 900; color: #ffd700; letter-spacing: 2.5px; }

  .calendar-badge {
    position: absolute; top: 14px; right: 14px;
    background: linear-gradient(135deg, #ffcc00, #ff8c00);
    color: #000;
    padding: 10px 22px;
    border-radius: 14px;
    text-align: right;
    box-shadow: 0 4px 20px rgba(0,0,0,0.7);
    line-height: 1.25;
  }
  .cal-date { font-size: 22px; font-weight: 900; letter-spacing: 0.5px; }
  .cal-day { font-size: 18px; font-weight: 900; letter-spacing: 1.5px; }

  .main-hero-bar {
    background: linear-gradient(90deg, #ffb703 0%, #ffd000 50%, #ffb703 100%);
    border-radius: 14px;
    padding: 10px 20px;
    text-align: center;
    box-shadow: 0 4px 20px rgba(255, 204, 0, 0.45);
    margin-bottom: 10px;
  }
  .main-hero-title {
    color: #000;
    font-size: 42px;
    font-weight: 900;
    font-style: italic;
    letter-spacing: 2px;
    text-transform: uppercase;
  }
  .main-hero-sub { color: #000; font-size: 16px; font-weight: 900; font-style: italic; }

  /* Big Question Box */
  .q-box {
    background: #090e16;
    border: 3px solid #ffcc00;
    border-radius: 14px;
    padding: 16px 22px;
    font-size: 24px;
    font-weight: 900;
    line-height: 1.4;
    color: #fff;
    box-shadow: 0 0 18px rgba(255, 204, 0, 0.25);
    margin-bottom: 10px;
  }

  /* Interactive Chart Canvas */
  .chart-canvas {
    background: #080c14;
    border: 2px solid #ffcc00;
    border-radius: 14px;
    padding: 12px;
    display: flex; justify-content: center; align-items: center;
    margin-bottom: 12px;
  }
  .chart-canvas svg { width: 100%; max-height: 160px; }

  /* Options with Big Bold Fonts */
  .options-grid {
    display: flex; flex-direction: column; gap: 10px; margin-bottom: 10px;
  }
  .opt-btn {
    background: #0d1320;
    border: 2.5px solid #ffcc00;
    border-radius: 12px;
    padding: 14px 20px;
    font-size: 21px;
    font-weight: 900;
    color: #fff;
    display: flex; align-items: center; gap: 18px;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.5);
  }
  .opt-badge {
    width: 44px; height: 44px;
    background: linear-gradient(135deg, #ffd700, #ff9100);
    color: #000;
    border-radius: 10px;
    display: flex; align-items: center; justify-content: center;
    font-weight: 900; font-size: 24px;
  }

  .cta-banner {
    background: rgba(255, 204, 0, 0.15);
    border: 2.5px dashed #ffcc00;
    border-radius: 12px;
    padding: 14px 20px;
    text-align: center;
    font-size: 22px;
    font-weight: 900;
    color: #ffcc00;
    margin-bottom: 8px;
  }

  .footer-banner {
    background: #090e16;
    border: 2px solid #ffcc00;
    border-radius: 10px;
    padding: 10px 20px;
    display: flex; justify-content: space-between; align-items: center;
    font-weight: 900; font-size: 17px; color: #ffcc00;
  }
</style>
</head>
<body>

  <div class="canvas-frame">

    <div class="header-media">
      <img src="data:image/jpeg;base64,$b64" alt="3D Bull">
      <div class="header-overlay"></div>
      
      <div class="brand-badge">
        <span style="font-size: 28px;">📈</span>
        <div>
          <h2>@tradestationn</h2>
          <p>TRADE • ANALYSE • GROW</p>
        </div>
      </div>

      <div class="calendar-badge">
        <div class="cal-date">📅 16 NOV 2026</div>
        <div class="cal-day">MONDAY</div>
      </div>
    </div>

    <div class="main-hero-bar">
      <div class="main-hero-title">DAILY TRADING QUIZ</div>
      <div class="main-hero-sub">Test Your Price Action IQ #42</div>
    </div>

    <div class="q-box">
      ❓ <strong>Question:</strong> Price breaks above key resistance with a long upper rejection wick (Shooting Star). What is the highest probability move?
    </div>

    <div class="chart-canvas">
      <svg viewBox="0 0 500 120">
        <line x1="20" y1="45" x2="480" y2="45" stroke="#ff3d00" stroke-width="3" stroke-dasharray="6,4"/>
        <text x="340" y="38" fill="#ff3d00" font-size="14" font-weight="900">MAJOR RESISTANCE</text>

        <rect x="70" y="60" width="18" height="40" fill="#00e676" rx="2"/>
        <line x1="79" y1="50" x2="79" y2="105" stroke="#00e676" stroke-width="2.5"/>

        <rect x="130" y="50" width="18" height="35" fill="#00e676" rx="2"/>
        <line x1="139" y1="40" x2="139" y2="95" stroke="#00e676" stroke-width="2.5"/>

        <rect x="190" y="55" width="18" height="25" fill="#ff3d00" rx="2"/>
        <line x1="199" y1="45" x2="199" y2="90" stroke="#ff3d00" stroke-width="2.5"/>

        <rect x="250" y="46" width="18" height="35" fill="#00e676" rx="2"/>
        <line x1="259" y1="40" x2="259" y2="90" stroke="#00e676" stroke-width="2.5"/>

        <!-- Trap Candle -->
        <rect x="310" y="46" width="20" height="15" fill="#ff3d00" rx="2"/>
        <line x1="320" y1="10" x2="320" y2="70" stroke="#ff3d00" stroke-width="3"/>
        <circle cx="320" cy="40" r="28" stroke="#ffd700" stroke-width="3" fill="none" stroke-dasharray="5,4"/>
        <text x="355" y="25" fill="#ffd700" font-size="15" font-weight="900">⚠️ WHAT IS THIS?</text>
      </svg>
    </div>

    <div class="options-grid">
      <div class="opt-btn">
        <div class="opt-badge">A</div>
        <div>Strong Bullish Breakout Continuation (Buy Calls)</div>
      </div>
      <div class="opt-btn">
        <div class="opt-badge">B</div>
        <div>Liquidity Sweep / Bull Trap (Expect Sharp Reversal)</div>
      </div>
      <div class="opt-btn">
        <div class="opt-badge">C</div>
        <div>Multi-Day Sideways Consolidation Range</div>
      </div>
      <div class="opt-btn">
        <div class="opt-badge">D</div>
        <div>Guaranteed Opening Gap-Up Next Morning</div>
      </div>
    </div>

    <div class="cta-banner">
      💬 Drop your answer (A, B, C, or D) below before checking the caption! 👇
    </div>

    <div class="footer-banner">
      <div>📊 Follow @tradestationn for daily market quizzes</div>
      <div style="color: #ffd700;">Save & Share 📌</div>
    </div>

  </div>

</body>
</html>
"@
[System.IO.File]::WriteAllText("C:\Users\ADMIN\.gemini\antigravity\scratch\instagram-trading-automation\fancy_quiz_v2.html", $quiz_html)
