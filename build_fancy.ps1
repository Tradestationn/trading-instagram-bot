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

  /* Header Graphic Area */
  .header-media {
    position: relative;
    width: 100%;
    height: 270px;
    border-radius: 14px;
    overflow: hidden;
    margin-bottom: 10px;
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

  /* Logo top left */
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

  /* Date badge top right */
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

  /* Giant Yellow Post Market Report Banner */
  .main-hero-bar {
    background: linear-gradient(90deg, #ffb703 0%, #ffd000 50%, #ffb703 100%);
    border-radius: 14px;
    padding: 10px 20px;
    text-align: center;
    box-shadow: 0 4px 18px rgba(255, 204, 0, 0.4);
    margin-bottom: 12px;
  }
  .main-hero-title {
    color: #000;
    font-size: 42px;
    font-weight: 900;
    font-style: italic;
    letter-spacing: 1.5px;
    text-transform: uppercase;
  }

  /* Section 1: Market Closing */
  .closing-card {
    background: #090e16;
    border: 2.5px solid #ffcc00;
    border-radius: 14px;
    padding: 12px 18px;
    box-shadow: 0 0 15px rgba(255, 204, 0, 0.2);
    margin-bottom: 12px;
  }
  .closing-title {
    text-align: center;
    font-size: 22px;
    font-weight: 900;
    color: #ffcc00;
    letter-spacing: 1px;
    margin-bottom: 10px;
    text-transform: uppercase;
  }
  .closing-rows {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px 30px;
  }
  .c-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 18px;
    font-weight: 800;
  }
  .c-lbl { color: #ffffff; }
  .c-green { color: #00e676; font-size: 18px; font-weight: 900; }
  .c-red { color: #ff3d00; font-size: 18px; font-weight: 900; }

  /* Section 2: Support & Resistance */
  .snr-card {
    margin-bottom: 12px;
  }
  .snr-header-pill {
    background: linear-gradient(90deg, #ffb703, #ffd000);
    color: #000;
    text-align: center;
    padding: 6px;
    font-size: 18px;
    font-weight: 900;
    border-radius: 10px;
    margin-bottom: 8px;
    text-transform: uppercase;
    letter-spacing: 1px;
  }
  .snr-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
  }
  .sup-block {
    background: #07150c;
    border: 2px solid #00c853;
    border-radius: 10px;
    overflow: hidden;
  }
  .sup-pill {
    background: #00873e;
    color: #fff;
    text-align: center;
    font-size: 15px;
    font-weight: 900;
    padding: 4px;
    text-transform: uppercase;
  }
  .sup-nums {
    padding: 8px;
    text-align: center;
    font-size: 20px;
    font-weight: 900;
    color: #fff;
  }

  .res-block {
    background: #190909;
    border: 2px solid #ff1744;
    border-radius: 10px;
    overflow: hidden;
  }
  .res-pill {
    background: #b71c1c;
    color: #fff;
    text-align: center;
    font-size: 15px;
    font-weight: 900;
    padding: 4px;
    text-transform: uppercase;
  }
  .res-nums {
    padding: 8px;
    text-align: center;
    font-size: 20px;
    font-weight: 900;
    color: #fff;
  }

  /* 2-Column Boxes (Sectors & Stocks) */
  .split-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
    margin-bottom: 12px;
  }

  .pill-green-hdr {
    background: linear-gradient(90deg, #00b0ff, #00e676);
    color: #000;
    font-size: 16px;
    font-weight: 900;
    padding: 6px 12px;
    border-radius: 10px 10px 0 0;
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }
  .pill-green-body {
    background: #07150c;
    border: 2px solid #00e676;
    border-top: none;
    border-radius: 0 0 10px 10px;
    padding: 8px 14px;
  }

  .pill-red-hdr {
    background: linear-gradient(90deg, #d50000, #ff1744);
    color: #fff;
    font-size: 16px;
    font-weight: 900;
    padding: 6px 12px;
    border-radius: 10px 10px 0 0;
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }
  .pill-red-body {
    background: #190909;
    border: 2px solid #ff1744;
    border-top: none;
    border-radius: 0 0 10px 10px;
    padding: 8px 14px;
  }

  .pill-gold-hdr {
    background: linear-gradient(90deg, #ff9100, #ffd700);
    color: #000;
    font-size: 16px;
    font-weight: 900;
    padding: 6px 12px;
    border-radius: 10px 10px 0 0;
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }
  .pill-gold-body {
    background: #141108;
    border: 2px solid #ffd700;
    border-top: none;
    border-radius: 0 0 10px 10px;
    padding: 8px 14px;
  }

  .item-line {
    display: flex;
    justify-content: space-between;
    font-size: 16px;
    font-weight: 800;
    margin-bottom: 4px;
  }
  .item-line:last-child { margin-bottom: 0; }
  .it-name { color: #ffffff; }
  .it-green { color: #00e676; font-weight: 900; }
  .it-red { color: #ff3d00; font-weight: 900; }

  /* Bottom Row: FII-DII & Takeaway */
  .bottom-split {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
    margin-bottom: 10px;
  }
  .fii-panel {
    background: #090e16;
    border: 2px solid #ffcc00;
    border-radius: 10px;
    padding: 8px 14px;
  }
  .fii-hdr {
    font-size: 15px;
    font-weight: 900;
    color: #ffcc00;
    text-transform: uppercase;
    margin-bottom: 4px;
  }
  .fii-data {
    font-size: 15px;
    font-weight: 800;
    color: #ffffff;
    line-height: 1.3;
  }

  .takeaway-panel {
    background: #090e16;
    border: 2px solid #ffcc00;
    border-radius: 10px;
    padding: 8px 14px;
  }
  .takeaway-hdr {
    font-size: 15px;
    font-weight: 900;
    color: #ffcc00;
    text-transform: uppercase;
    margin-bottom: 4px;
  }
  .takeaway-text {
    font-size: 14px;
    font-weight: 800;
    color: #e0e0e0;
    line-height: 1.3;
  }

  /* Footer Bar */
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

    <!-- Header Graphic with 3D Bull & BSE Tower -->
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

    <!-- Huge Post Market Report Banner -->
    <div class="main-hero-bar">
      <div class="main-hero-title">POST MARKET REPORT</div>
    </div>

    <!-- Section 1: Market Closing -->
    <div class="closing-card">
      <div class="closing-title">📊 MARKET CLOSING</div>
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

    <!-- Section 2: Support & Resistance -->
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

    <!-- Section 3: Sector Performance -->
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

    <!-- Section 4: Gainers vs Losers -->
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

    <!-- Section 5: FII-DII & Takeaway -->
    <div class="bottom-split">
      <div class="fii-panel">
        <div class="fii-hdr">🪙 FII - DII ACTIVITY</div>
        <div class="fii-data">
          FII: +7,212 Cr | DII: -7,173 Cr<br>
          <span style="color: #00e676; font-weight: 900;">Net: +39.69 Cr</span>
        </div>
      </div>

      <div class="takeaway-panel">
        <div class="takeaway-hdr">⚡ MARKET TAKEAWAY</div>
        <div class="takeaway-text">
          NIFTY firmly above 25,100; PSU Banks & Pharma leading the rally.
        </div>
      </div>
    </div>

    <!-- Footer -->
    <div class="footer-banner">
      <div>📊 Follow @tradestationn for daily market updates</div>
      <div style="color: #ffd700;">Save for Tomorrow 📌</div>
    </div>

  </div>

</body>
</html>
"@

[System.IO.File]::WriteAllText("C:\Users\ADMIN\.gemini\antigravity\scratch\instagram-trading-automation\fancy_postmarket.html", $html)
