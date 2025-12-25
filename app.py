# -*- coding: utf-8 -*-
"""
Ace Attorney-like Web UI — Ally Manual Advance (N) + Hero Monologue Gate
+ Longer Splashes + Per-Witness Shuffled Evidence (FINAL)

- 조력자 대사: 자동 진행 금지 → [다음(N)]을 눌러야 주인공(변호사) 독백 출력
- 주인공 독백을 본 뒤에야 E로 증거 제시 가능(독백 스킵 방지)
- 초상: 기본 contain, 정사각에 가까우면 cover(F로 수동 전환)
- 스플래시: "잠깐!!!" 1.6s, 엔딩 "사건 해결!" 3.5s
- 증거: ★ 증인에 들어갈 때 1회 섞어 고정(왼쪽 패널/증거 제시 창 동일한 랜덤 순서)
Run:
    pip install flask
    python app.py
Open:
    http://127.0.0.1:5000
"""
from flask import Flask, render_template_string

app = Flask(__name__)

HTML = r"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Ace Attorney-like Web</title>
<style>
  :root{
    --bg:#0a0e14; --bg2:#0c1421; --panel:#0e1727; --edge:#1b2a44; --text:#eaf2ff;
    --accent:#ff3b3b; --accent2:#ff8a00; --good:#36d49a; --bad:#ff5a6e; --hint:#66b3ff; --gold:#ffd166;
  }
  *{box-sizing:border-box} html,body{height:100%}
  body{
    margin:0; color:var(--text);
    background:
      radial-gradient(1200px 700px at 70% -20%, #16315755, transparent 60%),
      radial-gradient(900px 600px at -10% 120%, #1b2445aa, transparent 60%),
      linear-gradient(180deg,var(--bg),var(--bg2));
    font:16px/1.5 "Noto Sans KR", system-ui, -apple-system, Segoe UI, Roboto, Apple SD Gothic Neo, Malgun Gothic, sans-serif;
    transition: background 600ms ease;
  }
  body.ending{
    background:
      radial-gradient(1100px 700px at 50% -20%, #ffd16633, transparent 60%),
      radial-gradient(900px 600px at 120% 120%, #ffb70322, transparent 60%),
      linear-gradient(180deg,#2b1800,#000000);
  }

  .wrap{max-width:1120px;margin:0 auto;padding:18px}
  .hdr{
    display:flex;align-items:center;justify-content:space-between;
    padding:10px 14px;margin-bottom:12px;
    background:linear-gradient(180deg,#101a2a,#0c1524);
    border:2px solid var(--edge); border-radius:14px;
    box-shadow:0 12px 30px rgba(0,0,0,.35), inset 0 1px 0 #21304a;
  }
  .hdr .title{font-weight:900;letter-spacing:.5px}
  .hdr svg{width:26px;height:26px;margin-right:8px;vertical-align:-4px}
  .court{display:flex;align-items:center;gap:8px}
  .badge{padding:6px 10px;border-radius:999px;border:1px solid #274265;background:#0e1626;color:#cddbf3;font-size:13px}
  .layout{display:grid;grid-template-columns:280px 1fr;gap:14px}
  @media (max-width:900px){.layout{grid-template-columns:1fr}}
  .panel{background:linear-gradient(180deg,#0e1626,#0b1220); border:1px solid var(--edge); border-radius:16px; box-shadow:0 10px 24px rgba(0,0,0,.3)}
  .left{padding:14px;min-height:140px}
  .left h3{margin:0 0 10px;font-size:14px;letter-spacing:.4px;color:#a9b7cc;text-transform:uppercase}
  .ev-grid{display:grid;grid-template-columns:1fr;gap:8px;max-height:45vh;overflow:auto}
  .ev{border:1px solid #22324d;background:#0d1423;border-radius:12px;padding:10px;transition:.15s}
  .ev:hover{transform:translateY(-2px); box-shadow:0 6px 14px rgba(0,0,0,.35)}
  .ev b{color:#d7e9ff}
  .muted{color:#8ca1bf;font-size:13px}

  .topbar{display:flex;align-items:center;justify-content:space-between;padding:10px 12px;border-bottom:1px solid var(--edge)}
  .chips{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
  .chip{padding:6px 10px;border-radius:999px;background:#0f1829;border:1px solid #203253;color:#cfe1ff;font-size:13px}
  .penalty{display:flex;gap:6px;align-items:center}
  .pseg{width:40px;height:14px;border-radius:6px;background:#1d2b44;border:1px solid #2a3e64;position:relative;overflow:hidden}
  .pseg.fill::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,#36d49a,#6be3b7);box-shadow:inset 0 0 6px rgba(0,0,0,.25)}

  .shake{animation:shake .5s linear;}
  @keyframes shake{0%,100%{transform:translate(0,0)}20%{transform:translate(-6px,2px)}40%{transform:translate(6px,-2px)}60%{transform:translate(-4px,2px)}80%{transform:translate(4px,-1px)}}

  /* === 배경 크게 + 초상 비율 보정(기본 contain) === */
  .courtroom{ position:relative; display:flex; flex-direction:column; gap:14px; padding:14px; min-height:clamp(460px, 62vw, 780px) }
  .court-bg{
    position:relative;
    height:clamp(340px, 45vw, 600px);
    background:url("/static/bg/법정.png") no-repeat center/cover;
    border-radius:12px; box-shadow: inset 0 0 80px rgba(0,0,0,.45);
    overflow:hidden;
  }
  .portrait{
    position:absolute; left:16px; bottom:16px;
    width:clamp(140px, 18vw, 240px);
    aspect-ratio: 1 / 1;
    border-radius:16px; border:2px solid #203253;
    background:linear-gradient(180deg,#0b1220,#0a111d);
    display:flex; align-items:center; justify-content:center; font-weight:900; color:#9cafd2;
    overflow:hidden;
  }
  .portrait img{
    width:100%; height:100%;
    object-fit: contain;            /* 기본 안전모드 */
    object-position: center;
    border-radius:14px;
    background:#000;               /* 레터박스 */
  }
  .portrait.cover img{ object-fit: cover; background:transparent; }  /* 정사각형에 가깝다면 꽉 채움 */

  .dialog{
    position:relative;
    display:flex;flex-direction:column;gap:10px;flex:1;
    background:linear-gradient(180deg,#0c1629,#0a1324);
    border:1px solid #203253;border-radius:16px;overflow:hidden
  }
  .namebar{padding:10px 14px;background:linear-gradient(180deg,#13203a,#0f1a30);border-bottom:1px solid #1d2e50;font-weight:900}
  .textbox{padding:16px 14px;min-height:140px;font-size:17px}

  .controls{display:flex;flex-wrap:wrap;gap:8px;padding:12px;border-top:1px solid var(--edge);background:linear-gradient(180deg,#0f1a30,#0c1629)}
  button{cursor:pointer;background:#0f1a2d;color:var(--text);border:1px solid #233656;border-radius:12px;padding:10px 14px;font-weight:800;letter-spacing:.2px;transition:.15s}
  button:hover{transform:translateY(-1px); background:#13223a}
  .accent{background:linear-gradient(180deg,#1e3e6a,#152a49);border-color:#295083}
  .good{background:linear-gradient(180deg,#1b5a45,#134032);border-color:#1e7156}
  .warn{background:linear-gradient(180deg,#6a3e1e,#492a15);border-color:#835329}
  .kbd{font-family:ui-monospace,Consolas,monospace;background:#0c1424;border:1px solid #1f2e49;border-radius:8px;padding:2px 6px;font-size:12px;color:#b9c9e4}

  dialog{background:#0c1322;border:1px solid #203253;border-radius:14px;color:#fff;padding:0;max-width:720px}
  dialog::backdrop{background:rgba(0,0,0,.6)}
  .dlg-head{padding:12px 14px;border-bottom:1px solid #203253;font-weight:900}
  .dlg-body{padding:12px;max-height:60vh;overflow:auto;display:grid;grid-template-columns:1fr 1fr;gap:10px}
  @media (max-width:640px){.dlg-body{grid-template-columns:1fr}}
  .e-card{border:1px solid #22324d;background:#0d1423;border-radius:12px;padding:10px;display:flex;flex-direction:column;gap:8px}
  .dlg-foot{display:flex;gap:10px;justify-content:flex-end;padding:12px 14px;border-top:1px solid #203253}

  .ending-splash{
    position:fixed;inset:0;display:none;place-items:center;pointer-events:none;
    font-size:72px;font-weight:900;color:var(--gold);
    text-shadow:0 0 12px #ffffffaa,0 0 36px #ff8800aa;
    animation:endingFade 2.8s ease-out forwards; /* 길이 살짝↑ */
  }
  @keyframes endingFade{
    0%{opacity:0;transform:scale(.8)}
    30%{opacity:1;transform:scale(1.05)}
    100%{opacity:0;transform:scale(1.2)}
  }

  .splash{position:fixed;inset:0;display:none;place-items:center;pointer-events:none}
  .splash.show{display:grid;animation:fade .6s ease-out forwards}
  @keyframes fade{0%{opacity:0;transform:scale(.98)}10%{opacity:1}100%{opacity:0;transform:scale(1)}}
  .objection{font-weight:900;font-size:64px;color:#fff;letter-spacing:1px;text-shadow:0 0 0 #fff, 0 0 12px #ff0000, 0 0 36px #b30000;
             -webkit-text-stroke:2px #9b0000; transform:skew(-8deg) rotate(-4deg);}

  .hintToast{position:fixed;bottom:18px;left:50%;transform:translateX(-50%);background:#0f1b31;border:1px solid #203253;border-radius:10px;padding:10px 14px;opacity:0;transition:.25s;pointer-events:none}
  .hintToast.show{opacity:1;transform:translateX(-50%) translateY(-4px)}
</style>
</head>
<body>
  <div class="wrap">
    <div class="hdr">
      <div class="court">
        <svg viewBox="0 0 24 24" fill="none"><path d="M7 10h10l-1 8H8l-1-8Z" stroke="#cfe1ff" stroke-width="1.6"/><path d="M12 4v4" stroke="#cfe1ff" stroke-width="1.6"/><rect x="10" y="2" width="4" height="2" rx="1" fill="#cfe1ff"/></svg>
        <div class="title">Ace Attorney-like Web — <span style="color:#cfe1ff">법정 개정</span></div>
      </div>
      <div class="badge">단축키: <span class="kbd">H</span> <span class="kbd">E</span> <span class="kbd">R</span> <span class="kbd">N</span> <span class="kbd">F</span></div>
    </div>

    <!-- Menu -->
    <div id="menu" class="menu">
      <div class="panel" style="padding:18px">
        <h2>재판 1 — 회사 본사 사건 <span class="badge">피고인</span></h2>
        <div class="muted">설비 로그·출입기록·배송증 — 기억의 함정을 깨라.</div>
        <div style="display:flex;gap:10px;flex-wrap:wrap;margin-top:8px">
          <button class="accent" onclick="startTrial(0)">시작하기</button>
          <span class="muted">단축키: <span class="kbd">1</span></span>
        </div>
      </div>

      <div class="panel" style="padding:18px">
        <h2>재판 2 — 연구소 설계도 도난 <span class="badge">피고인</span></h2>
        <div class="muted">전자 로그가 시간의 거짓을 폭로한다.</div>
        <div style="display:flex;gap:10px;flex-wrap:wrap;margin-top:8px">
          <button class="accent" onclick="startTrial(1)">시작하기</button>
          <span class="muted">단축키: <span class="kbd">2</span></span>
        </div>
      </div>

      <div class="panel" style="padding:18px">
        <h2>재판 3 — 극장의 추락사 <span class="badge">피고인</span></h2>
        <div class="muted">절단 흔적·음향 로그·특약 변경, 무대 뒤의 진실.</div>
        <div style="display:flex;gap:10px;flex-wrap:wrap;margin-top:8px">
          <button class="accent" onclick="startTrial(2)">시작하기</button>
          <span class="muted">단축키: <span class="kbd">3</span></span>
        </div>
      </div>
    </div>

    <!-- App -->
    <div id="app" class="layout" style="display:none">
      <aside class="panel left">
        <h3>증거품</h3>
        <div id="evidenceList" class="ev-grid"></div>
      </aside>

      <section class="panel">
        <div class="topbar">
          <div class="chips">
            <span id="trialTitle" class="chip"></span>
            <span id="witnessChip" class="chip"></span>
          </div>
          <div class="penalty" id="penalty"></div>
        </div>

        <div class="courtroom" id="courtroom">
          <div class="court-bg">
            <div class="portrait" id="portrait">판사</div>
          </div>

        <div class="dialog">
            <div class="namebar" id="namebar">판사</div>
            <div class="textbox" id="textbox">법정에 질서! 질서를 지키십시오!</div>
            <div class="controls">
              <button onclick="pressHint()">추궁 <span class="kbd">H</span></button>
              <button class="accent" onclick="openPresent()">증거 제시 <span class="kbd">E</span></button>
              <button onclick="replay()">증언 다시 보기 <span class="kbd">R</span></button>
              <button onclick="openHistory()">기록 보기</button>
              <button class="good" onclick="nextLine()">다음 <span class="kbd">N</span></button>
              <div style="flex:1"></div>
              <button class="warn" onclick="backToMenu()">메뉴로</button>
            </div>
          </div>
        </div>
      </section>
    </div>

    <!-- Evidence Dialog -->
    <dialog id="dlg">
      <div class="dlg-head">증거 제시</div>
      <div class="dlg-body" id="dlgBody"></div>
      <div class="dlg-foot">
        <button onclick="closeDlg()">닫기</button>
      </div>
    </dialog>

    <!-- History Dialog -->
    <dialog id="histDlg">
      <div class="dlg-head">대화 기록</div>
      <div class="dlg-body" id="histBody" style="grid-template-columns:1fr; gap:6px;"></div>
      <div class="dlg-foot">
        <button onclick="closeHistory()">닫기</button>
        <button onclick="clearHistory()">기록 비우기</button>
      </div>
    </dialog>
  </div>

  <!-- Objection Splash -->
  <div id="splash" class="splash"><div class="objection">잠깐!!!</div></div>
  <!-- Ending Splash -->
  <div id="endingSplash" class="ending-splash">사건 해결!</div>

  <div id="hintToast" class="hintToast">힌트</div>

<script>
/* ---------- 시나리오 데이터 (진범 꼬리표 없음) ---------- */
const TRIALS = [
  { /* 1) 회사 본사 사건 */
    title:"회사 본사 사건", defendant:"피고인",
    intro:[
      ["판사","지금부터 본사 18층 복도에서 발생한 사망 사건의 공판을 시작합니다."],
      ["검사","피고인은 피해자와 다툰 기록으로 유력 용의자로 지목되었습니다."],
      ["변호사","(피고인은 희생양이다. 증언의 모순을 파고들면 진실이 드러난다.)"],
    ],
    witnesses:[
      { name:"증인 1 (일반 목격자)",
        testimony:[
          "9시 정각쯤 복도에서 크게 다투는 소리를 들었습니다.",
          "잠시 후 엘리베이터 경고음이 울렸죠. 기억이 선명합니다.",
          "그리고 파란 우산 든 남자가 뛰어나오는 걸 봤는데… 피고인 같았어요.",
        ],
        evidence:[
          {name:"엘리베이터 장애 보고서", desc:"08:45~09:15 동안 정지 상태. 경고음 발생 불가."},
          {name:"분실물 우산 태그", desc:"사내 물류 ‘CS-DELIV’ 로고가 붙은 파란 우산."},
          {name:"피고인 출입기록", desc:"08:55 이후 이동 내역 없음 (계단 이용 기록도 없음)."},
        ],
        correct:"엘리베이터 장애 보고서",
        hint:[["변호사","(‘경고음’이 정말 났는지, 설비 기록을 보자.)"]],
        rebuttal:[
          ["변호사","잠깐!!! 그 시간 엘리베이터는 정지 상태였습니다. 경고음이 울릴 수 없었죠!"],
          ["증인","어… 그랬나요? 제가 착각을…"],
          ["변호사","즉, 기억이 혼동되어 있습니다. ‘피고인 같았다’는 주장도 신빙성이 낮습니다."],
        ],
      },
      { name:"증인 2 (회사 팀장)",
        testimony:[
          "나는 9시 5분에 이미 내 자리였습니다.",
          "피해자를 마지막으로 본 건 어제고, 오늘은 보지 못했습니다.",
          "CCTV도 이상 없더군요. 피고인이 의심스럽습니다.",
        ],
        evidence:[
          {name:"보안카드 출입 로그", desc:"해당 카드로 09:04 피해자 사무실 출입 기록."},
          {name:"메신저 기록", desc:"09:02 ‘지금 바로 와.’ — 발신자: 팀장."},
          {name:"CCTV 캡처", desc:"해당 구간 프레임 드롭 흔적(타임코드 불안정)."},
        ],
        correct:"보안카드 출입 로그",
        hint:[["변호사","(‘자리였다’는 주장 vs 전자기록. 숫자는 거짓말하지 않는다.)"]],
        rebuttal:[
          ["변호사","잠깐!!! 09시 4분에 피해자 사무실을 출입했습니다. 자리에 있었다는 진술은 성립하지 않습니다!"],
          ["검사","뭐라구요!?"],
          ["변호사","게다가 9시 2분엔 피해자에게 메시지를 보내 호출했습니다."],
        ],
      },
      { name:"증인 3 (배달원)",
        testimony:[
          "저는 9시쯤 18층에 택배를 전달했습니다.",
          "복도에 파란 우산이 놓여 있었고요.",
          "그때 누구와도 마주치지 않았습니다.",
        ],
        evidence:[
          {name:"배송 영수증", desc:"09:03 수령 서명: ‘팀장’ — 피해자실 앞에서 수령."},
          {name:"유리문 반사 캡처", desc:"문 유리에 빨간 줄무늬 넥타이 실루엣."},
          {name:"미끄럼 표지 사진", desc:"08:30 설치. 바닥은 건조."},
        ],
        correct:"배송 영수증",
        hint:[["변호사","(‘누구도 보지 못했다’는 말… 누가 택배를 받았는지 보자.)"]],
        rebuttal:[
          ["변호사","잠깐!!! 09:03 ‘팀장’ 서명이 남아 있습니다. 분명 누군가를 마주쳤습니다."],
          ["증인","아… 서류를 들이밀던 분이 있었어요. 바빠서 얼굴을…"],
          ["변호사","이제 더는 부정할 수 없습니다."],
          ["판사","증거와 진술을 종합하면, 진범은 팀장으로 보입니다!"],
        ],
      },
    ],
    ending:[
      ["판사","피고인에게 무죄를 선고합니다!"],
      ["검사","큭… 이번은 졌군요."],
      ["변호사","(작은 디테일이 거만함을 무너뜨렸다. 진실은 하나다.)"],
      ["시스템","=== 사건 해결 ==="],
      ["시스템","정의는 언제나 법정에서 빛난다."]
    ],
  },
  { /* 2) 연구소 설계도 도난 */
    title:"연구소 설계도 도난", defendant:"피고인",
    intro:[
      ["판사","연구소의 신기술 설계도 도난 사건에 대한 심리를 시작합니다."],
      ["검사","피고인은 보안 담당자. 접근 권한을 이용해 자료를 빼돌렸습니다."],
      ["변호사","(기록들을 교차 검증하자. 수치와 로그는 거짓말을 하지 않는다.)"],
    ],
    witnesses:[
      { name:"증인 1 (연구원)",
        testimony:[
          "밤 10시에 보안 담당자가 실험실에 들어갔어요.",
          "그 직후 금고 경보가 잠깐 울렸죠.",
          "제가 직접 시계를 보며 시간을 적었습니다.",
        ],
        evidence:[
          {name:"출입기록 카드", desc:"피고인 카드 사용 기록은 22:05. (증언 시각과 불일치)"},
          {name:"경보 로그", desc:"경보는 22:04에 3초간만 울림."},
          {name:"수첩 메모", desc:"수기로 ‘22:10?’ 낙서."},
        ],
        correct:"출입기록 카드",
        hint:[["변호사","(사람의 기억 vs 전자기록. 어느 쪽이 더 신뢰할까?)"]],
        rebuttal:[["변호사","잠깐!!! 전자 출입기록에 따르면 22:05입니다. 진술 시각은 부정확합니다."]],
      },
      { name:"증인 2 (야간 청소부)",
        testimony:[
          "밤새 실험실 불이 켜져 있었습니다.",
          "그래서 누군가 안에 있다고 생각했죠.",
          "나는 불을 끄지 않았습니다.",
        ],
        evidence:[
          {name:"전기 검침표", desc:"22시~익일 2시 전력 사용량 거의 0."},
          {name:"조도 센서 로그", desc:"23:00 이후 실내 조도 ‘어두움’ 유지."},
          {name:"근태 기록", desc:"22:30 퇴실."},
        ],
        correct:"전기 검침표",
        hint:[["변호사","(불이 켜져 있었다면 전력 사용량이 0일 수 없다.)"]],
        rebuttal:[["변호사","그 증언은 성립하지 않습니다! 전기 검침표는 밤새 전력 소모가 거의 없었다고 말합니다."]],
      },
      { name:"증인 3 (경영진)",
        testimony:[
          "USB에 저장된 설계도 파일의 타임스탬프가 증거입니다.",
          "피고인이 저장한 시간이 분명히 찍혀 있죠.",
          "서버도 그 시각을 기록했습니다.",
        ],
        evidence:[
          {name:"서버 액세스 로그", desc:"해당 시각, 피고인 ID 접속 이탈. 관리자 계정 접근 흔적."},
          {name:"USB 해시 기록", desc:"해시가 2회 변경됨."},
          {name:"보안 정책 문서", desc:"관리자만 원격 타임스탬프 변경 가능."},
        ],
        correct:"서버 액세스 로그",
        hint:[["변호사","(서버 로그가 ‘진짜 시간’을 말해준다.)"]],
        rebuttal:[
          ["변호사","잠깐!!! 서버 로그에 관리자 계정 접근 흔적이 있습니다. 타임스탬프는 조작됐습니다!"],
          ["판사","그렇다면 저장 시간 증거는 신뢰할 수 없겠군요."],
          ["변호사","진범은 관리자 권한을 가진 내부 인물입니다."],
        ],
      },
    ],
    ending:[
      ["판사","피고인에게 무죄를 선고합니다!"],
      ["검사","…로그가 내 패배를 증명하는군."],
      ["변호사","(숫자와 기록은 결코 거짓말을 하지 않는다. 진실은 밝혀졌다.)"],
      ["시스템","=== 사건 해결 ==="],
      ["시스템","기록은 언제나 진범을 드러낸다."]
    ],
  },
  { /* 3) 극장의 추락사 */
    title:"극장의 추락사", defendant:"피고인",
    intro:[
      ["판사","공연 중 발생한 추락사 사건의 공판을 시작합니다."],
      ["검사","무대 장치 조작 흔적이 발견되었습니다. 피고인의 소행입니다."],
      ["변호사","(장치·음향·계약… 무대 뒤의 기록을 보자.)"],
    ],
    witnesses:[
      { name:"증인 1 (배우)",
        testimony:[
          "안전줄이 갑자기 끊어졌어요.",
          "고장은 리허설 때부터 있었죠.",
          "기술자가 수리하는 걸 봤습니다.",
        ],
        evidence:[
          {name:"무대 사진", desc:"안전줄은 ‘절단면’이 매끈. 마모가 아닌 절단."},
          {name:"리허설 보고서", desc:"이상 없음 기록."},
          {name:"수리 의뢰서", desc:"발행되지 않음."},
        ],
        correct:"무대 사진",
        hint:[["변호사","(‘고장’과 ‘절단’은 다르다. 단어에 속지 말자.)"]],
        rebuttal:[["변호사","잠깐!!! 사진을 보세요. 줄은 마모가 아니라 ‘칼로 절단’됐습니다!"]],
      },
      { name:"증인 2 (관객)",
        testimony:[
          "분명히 비명 소리를 들었습니다.",
          "그 비명 직후에 사람이 떨어졌죠.",
          "진짜였어요.",
        ],
        evidence:[
          {name:"음향 콘솔 로그", desc:"그 시각 ‘SFX_Scream01.wav’ 재생."},
          {name:"좌석 배치도", desc:"관객 위치."},
          {name:"공연 대본", desc:"그 장면에 비명 효과 표기."},
        ],
        correct:"음향 콘솔 로그",
        hint:[["변호사","(‘소리’의 출처를 확인하자. 기계는 거짓말을 하지 않는다.)"]],
        rebuttal:[["변호사","그 증언은 성립하지 않습니다! 그 비명은 효과음이었습니다!"]],
      },
      { name:"증인 3 (프로듀서)",
        testimony:[
          "보험금 서류는 사건 전에 이미 검토됐습니다.",
          "수정은 없었습니다.",
          "보상 처리엔 문제가 없습니다.",
        ],
        evidence:[
          {name:"보험 계약서", desc:"사건 ‘하루 전’ 급히 특약 수정. 보상 확대."},
          {name:"결재 라우팅 로그", desc:"해당 계정으로 야간 결재."},
          {name:"재무 메일", desc:"흥행 저조, 적자 우려."},
        ],
        correct:"보험 계약서",
        hint:[["변호사","(‘사건 하루 전’이라는 날짜를 보라.)"]],
        rebuttal:[
          ["변호사","잠깐!!! 보험 계약은 사건 ‘하루 전’ 급히 수정됐습니다. 보상이 비정상적으로 확대됐죠."],
          ["판사","그렇다면 동기가 충분하군요!"],
          ["변호사","진실은 무대 뒤에서 움직였습니다."],
        ],
      },
    ],
    ending:[
      ["판사","피고인에게 무죄를 선고합니다!"],
      ["검사","프로듀서… 당신이 이런 짓을 하다니!"],
      ["변호사","(무대 위의 조명은 꺼졌지만, 진실은 끝내 빛을 발했다.)"],
      ["시스템","=== 사건 해결 ==="],
      ["시스템","막이 내리고, 정의가 무대에 남는다."]
    ],
  },
];

/* ---------- Elements & State ---------- */
let state = {
  trialIdx: 0, witnessIdx: 0, lineIdx: 0,
  lives: 5, mode: 'intro',
  cued: false,
  waitingForEvidence: false,     // 증거 제시가 필요할 때 true
  allyFinished: false,           // 조력자 대사 타이핑 완료
  heroMonologueShown: false,     // 주인공 독백 출력 여부
  shuffledEvidence: [],          // ★ 이번 증인의 섞인 증거 목록(패널/다이얼로그 공용)
};

const $ = (q)=>document.querySelector(q);
const menuEl = $('#menu'); const appEl = $('#app');
const trialTitleEl = $('#trialTitle'); const witnessChipEl = $('#witnessChip');
const penaltyEl = $('#penalty'); const courtroomEl = $('#courtroom');
const portraitEl = $('#portrait'); const namebarEl = $('#namebar'); const textboxEl = $('#textbox');
const evidenceListEl = $('#evidenceList'); const dlg = $('#dlg'); const dlgBody = $('#dlgBody');
const histDlg = $('#histDlg'); const histBody = $('#histBody');
const hintToast = $('#hintToast'); const splash = $('#splash'); const endingSplash = $('#endingSplash');

/* ---------- 유틸: 셔플 ---------- */
function shuffle(arr){
  for(let i=arr.length-1;i>0;i--){
    const j = Math.floor(Math.random()*(i+1));
    [arr[i],arr[j]] = [arr[j],arr[i]];
  }
  return arr;
}

/* ---------- 역할 초상 ---------- */
const ROLE_PORTRAITS = {
  "판사": "/static/bg/판사.png",
  "검사": "/static/bg/검사.png",
  "변호사": "/static/bg/변호사.png",
  "조력자": "/static/bg/조력자.png",
};
function witnessPortraitPath(){ const n=state.trialIdx+1, m=state.witnessIdx+1; return `/static/bg/사건${n}증인${m}.png`; }
function defendantPortraitPath(){ const n=state.trialIdx+1; return `/static/bg/사건${n}피고인.png`; }

/* ---------- Portrait Setter (스마트 fit) ---------- */
function setPortraitByPathOrText(path, fallbackText){
  portraitEl.innerHTML = "";
  portraitEl.classList.remove('cover');   // 기본 contain
  const img = document.createElement('img');
  img.src = path; img.alt = fallbackText;
  img.onload = ()=> {
    const r = img.naturalWidth / img.naturalHeight; // 1이면 정사각
    if (r >= 0.90 && r <= 1.10) { portraitEl.classList.add('cover'); } // 정사각에 가까우면 채움
  };
  img.onerror = ()=>{ portraitEl.textContent = fallbackText; };
  portraitEl.appendChild(img);
}
function setRolePortrait(role){
  const url = ROLE_PORTRAITS[role];
  portraitEl.innerHTML = ""; portraitEl.classList.remove('cover');
  if(url){
    const img = document.createElement('img');
    img.src = url; img.alt = role;
    img.onerror = ()=>{ portraitEl.textContent = role; };
    img.loading = 'eager';
    img.onload = ()=> {
      const r = img.naturalWidth / img.naturalHeight;
      if (r >= 0.90 && r <= 1.10) portraitEl.classList.add('cover');
    };
    portraitEl.appendChild(img);
  }else{
    portraitEl.textContent = role;
  }
}
function setSpeaker(speaker){
  if (ROLE_PORTRAITS[speaker]) { setRolePortrait(speaker); namebarEl.textContent = speaker; return; }
  if (speaker === '증인' || speaker.startsWith('증인')) {
    const w = currentWitness();
    setPortraitByPathOrText(witnessPortraitPath(), w.name);
    namebarEl.textContent = w.name; return;
  }
  if (speaker === '피고인' || speaker.startsWith('피고인')) {
    setPortraitByPathOrText(defendantPortraitPath(), '피고인');
    namebarEl.textContent = '피고인'; return;
  }
  portraitEl.innerHTML = ''; portraitEl.textContent = speaker; namebarEl.textContent = speaker;
}

/* ---------- Audio ---------- */
let audioCtx = null;
function ensureAudioCtx(){ try{ if(!audioCtx) audioCtx = new (window.AudioContext||window.webkitAudioContext)(); if(audioCtx.state === 'suspended') audioCtx.resume(); }catch(e){} }
['click','keydown','pointerdown','touchstart'].forEach(ev=>{ window.addEventListener(ev, ensureAudioCtx, {once:true, passive:true}); });
function playBeep(freq=440, dur=0.06, vol=0.12){
  if(!audioCtx) return;
  try{
    const t=audioCtx.currentTime;
    const o=audioCtx.createOscillator(), g=audioCtx.createGain();
    o.type='square'; o.frequency.setValueAtTime(freq,t);
    o.connect(g); g.connect(audioCtx.destination);
    g.gain.setValueAtTime(vol,t);
    g.gain.exponentialRampToValueAtTime(0.0001, t+dur);
    o.start(t); o.stop(t+dur+0.02);
  }catch(e){}
}
let _lastObjectionAt = 0;
function playObjectionSfx(){
  if(!audioCtx) return;
  const now = performance.now(); if (now - _lastObjectionAt < 300) return; _lastObjectionAt = now;
  try{
    const t = audioCtx.currentTime;
    const osc = audioCtx.createOscillator(); const gain = audioCtx.createGain();
    osc.type = 'square'; osc.frequency.setValueAtTime(520, t); osc.frequency.exponentialRampToValueAtTime(980, t + 0.18);
    gain.gain.setValueAtTime(0.28, t); gain.gain.exponentialRampToValueAtTime(0.0001, t + 0.22);
    const delay = audioCtx.createDelay(0.25); delay.delayTime.value = 0.12;
    const fb = audioCtx.createGain(); fb.gain.value = 0.25;
    const dry = audioCtx.createGain(); dry.gain.value = 0.9;
    const wet = audioCtx.createGain(); wet.gain.value = 0.6;
    osc.connect(gain); gain.connect(dry); gain.connect(delay); delay.connect(fb); fb.connect(delay); delay.connect(wet);
    const master = audioCtx.createGain(); master.gain.value = 0.9; dry.connect(master); wet.connect(master); master.connect(audioCtx.destination);
    osc.start(t); osc.stop(t + 0.24);
    const kick = audioCtx.createOscillator(); kick.type='sine';
    const kg = audioCtx.createGain(); kick.frequency.setValueAtTime(150, t); kick.frequency.exponentialRampToValueAtTime(60, t + 0.18);
    kg.gain.setValueAtTime(0.22, t); kg.gain.exponentialRampToValueAtTime(0.0001, t + 0.2);
    kick.connect(kg); kg.connect(audioCtx.destination);
    kick.start(t); kick.stop(t + 0.22);
  }catch(e){}
}
function playHit(){
  if(!audioCtx) return;
  try{
    const t = audioCtx.currentTime;
    const o = audioCtx.createOscillator(), g = audioCtx.createGain();
    o.type='square'; o.frequency.setValueAtTime(700, t);
    g.gain.setValueAtTime(0.15, t); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.07);
    o.connect(g); g.connect(audioCtx.destination);
    o.start(t); o.stop(t + 0.08);
  }catch(e){}
}
function playFanfare(){
  if(!audioCtx) return;
  const t=audioCtx.currentTime;
  [523.25,659.25,783.99,1046.5].forEach((f,i)=>{
    const o=audioCtx.createOscillator(), g=audioCtx.createGain();
    o.type='sine'; o.frequency.setValueAtTime(f,t+i*0.25);
    g.gain.setValueAtTime(0.26,t+i*0.25); g.gain.exponentialRampToValueAtTime(0.0001,t+i*0.25+0.6);
    o.connect(g); g.connect(audioCtx.destination);
    o.start(t+i*0.25); o.stop(t+i*0.25+0.7);
  });
}

/* ---------- History ---------- */
const LOG = [];
function pushLog(speaker, text){
  LOG.push({ speaker, text, t: Date.now() });
  if(LOG.length>500) LOG.shift();
}
function openHistory(){
  histBody.innerHTML = "";
  if(LOG.length===0){
    histBody.innerHTML = "<div class='muted'>기록이 없습니다.</div>";
  }else{
    LOG.forEach(({speaker, text})=>{
      const row = document.createElement('div');
      row.className = "e-card";
      row.innerHTML = `<b>${speaker}</b><div class="muted" style="white-space:pre-wrap">${text}</div>`;
      histBody.appendChild(row);
    });
  }
  histDlg.showModal();
}
function closeHistory(){ histDlg.close(); }
function clearHistory(){ LOG.length = 0; openHistory(); }

/* ---------- Typewriter & Locks ---------- */
let typeInterval = null;
let typingLock = false;   // 타자중 스킵/입력 잠금
function typeText(text, cps=24, withBeep=true, speakerForLog=namebarEl.textContent, onDone=null, lock=false){
  if(typeInterval){ clearInterval(typeInterval); typeInterval=null; }
  textboxEl.innerHTML = '';
  let i=0;
  typingLock = !!lock;    // 필요 시 잠금 시작
  const period = 1000/Math.max(1,cps);
  typeInterval = setInterval(()=>{
    const ch = text[i] ?? '';
    textboxEl.textContent += ch;

    if(withBeep && /\S/.test(ch)){
      const jitter = (Math.random()*40)-20;
      playBeep(520 + jitter, 0.045, 0.10);
    }else if(withBeep && /[.,…]/.test(ch) && Math.random()<0.3){
      playBeep(380, 0.06, 0.08);
    }
    if(ch && /[!?]/.test(ch)) playHit();

    i++;
    if(i>=text.length){
      clearInterval(typeInterval); typeInterval=null;
      pushLog(speakerForLog, text);
      typingLock = false; // 타이핑 종료 시 잠금 해제
      if(typeof onDone === 'function'){ onDone(); }
    }
  }, period);
}
function skipTyping(){ if(typingLock) return; if(typeInterval){ clearInterval(typeInterval); typeInterval=null; } }

/* ---------- Helpers ---------- */
function currentTrial(){ return TRIALS[state.trialIdx]; }
function currentWitness(){ return currentTrial().witnesses[state.witnessIdx]; }

function renderPenalty(){
  penaltyEl.innerHTML = '';
  for(let i=0;i<5;i++){
    const seg = document.createElement('div'); seg.className='pseg';
    if(i < state.lives) seg.classList.add('fill');
    penaltyEl.appendChild(seg);
  }
}

/* ★ 왼쪽 패널은 섞인 목록(state.shuffledEvidence) 사용 */
function buildEvidenceList(){
  const evs = state.shuffledEvidence.length ? state.shuffledEvidence : currentWitness().evidence;
  evidenceListEl.innerHTML='';
  evs.forEach(ev=>{
    const div=document.createElement('div'); div.className='ev';
    div.innerHTML = `<b>${ev.name}</b><div class="muted">${ev.desc}</div>`;
    evidenceListEl.appendChild(div);
  });
}

function showToast(msg){
  hintToast.textContent = msg; hintToast.classList.add('show');
  setTimeout(()=>hintToast.classList.remove('show'), 1400);
}

/* --- FX & 프리로드 --- */
function shakeOnce(){ courtroomEl.classList.add('shake'); setTimeout(()=>courtroomEl.classList.remove('shake'), 520); }
/* objection splash 표시 시간을 1.6초로 연장 */
function showSplash(){
  splash.classList.add('show');
  setTimeout(()=>splash.classList.remove('show'), 1600);
}
/* 엔딩 스플래시 3.5초 유지 */
function showEndingSplash(){
  endingSplash.style.display='grid';
  setTimeout(()=>{endingSplash.style.display='none';}, 3500);
}
function preload(src){ const i = new Image(); i.src = src; return i; }

/* ---------- 흐름 제어 ---------- */
function startTrial(idx){
  document.body.classList.remove('ending');
  endingSplash.style.display='none';

  state = {
    trialIdx: idx, witnessIdx: 0, lineIdx: 0, lives: 5,
    mode: 'intro', cued:false, waitingForEvidence:false,
    allyFinished:false, heroMonologueShown:false,
    shuffledEvidence: [],  // 초기화
  };
  menuEl.style.display='none'; appEl.style.display='grid';
  trialTitleEl.textContent = `재판 ${idx+1} — ${currentTrial().title}`;
  witnessChipEl.textContent = `피고인`;
  renderPenalty();
  // 첫 증인을 들어가야 증거 목록 생성
  const [sp,tx]=currentTrial().intro[0];
  setSpeaker(sp);
  typeText(tx, 28, true, sp);
}

/* 증언 라인 */
function showTestimonyLine(i){
  const w = currentWitness();
  setPortraitByPathOrText(witnessPortraitPath(), w.name);
  namebarEl.innerHTML = `${w.name} <span class="badge" style="margin-left:8px">증언 ${i+1}</span>`;
  typeText(w.testimony[i], 26, true, w.name);
}

/* 조력자 Cue → (락) → 플레이어가 N을 눌러 주인공 독백 표시 → 그 뒤 E 허용 */
function playAllyCue(){
  state.cued = true;
  state.waitingForEvidence = true;      // 증거 제시 필요
  state.allyFinished = false;
  state.heroMonologueShown = false;

  setSpeaker('조력자');
  const allyLine = "(지금이야. 방금 진술에 틈이 있어. 기록을 대조해봐!)";
  // 조력자 대사는 끝까지 잠금, 자동 진행 없음
  typeText(allyLine, 30, true, '조력자', ()=> {
    state.allyFinished = true;
    showToast('이제 [다음(N)]으로 진행하세요');
  }, true);
}

function nextLine(){
  skipTyping();
  if(state.mode==='intro'){
    const lines=currentTrial().intro; state.lineIdx++;
    if(state.lineIdx>=lines.length){
      state.mode='testimony'; state.lineIdx=0; enterWitness(); return;
    }
    const [sp,tx]=lines[state.lineIdx];
    setSpeaker(sp); typeText(tx, 28, true, sp); return;
  }
  if(state.mode==='testimony'){
    // 조력자 단계 처리
    if(state.cued){
      if(!state.allyFinished){
        showToast('대사가 끝나면 진행됩니다.');
        return;
      }
      if(!state.heroMonologueShown){
        // 이제 주인공 독백을 출력(한 번만)
        setSpeaker('변호사');
        const attyLine = "(맞아… 이 모순을 찌를 '증거'를 제시한다 — <E> 키 또는 [증거 제시])";
        typeText(attyLine, 30, true, '변호사');
        state.heroMonologueShown = true;
        return;
      }
      // 주인공 독백 이후에는 E 필요
      if(state.waitingForEvidence){
        showToast('지금은 증거를 제시하세요 (E)');
        return;
      }
    }
    // 평소 진행
    const lines=currentWitness().testimony;
    if(state.lineIdx === lines.length-1 && !state.cued){ playAllyCue(); return; }
    state.lineIdx = (state.lineIdx + 1) % lines.length;
    showTestimonyLine(state.lineIdx);
    return;
  }
  if(state.mode==='rebuttal'){
    const lines=currentWitness().rebuttal; state.lineIdx++;
    if(state.lineIdx>=lines.length){
      state.witnessIdx++;
      if(state.witnessIdx>=currentTrial().witnesses.length){
        state.mode='ending'; state.lineIdx=0;
        document.body.classList.add('ending');
        const [sp,tx]=currentTrial().ending[0];
        setSpeaker(sp); typeText(tx, 28, true, sp);
        return;
      }
      state.mode='testimony'; state.lineIdx=0; enterWitness(); return;
    }
    const [sp,tx]=lines[state.lineIdx];
    setSpeaker(sp); typeText(tx, 30, true, sp); return;
  }
  if(state.mode==='ending'){
    const lines=currentTrial().ending; state.lineIdx++;
    if(state.lineIdx>=lines.length){
      showEndingSplash(); playFanfare();
      state.mode = 'ended';
      showToast('사건 종료! 메뉴로 돌아가거나 다른 사건을 시작하세요.');
      return;
    }
    const [sp,tx]=lines[state.lineIdx];
    setSpeaker(sp); typeText(tx, 28, true, sp); return;
  }
}

function enterWitness(){
  const w=currentWitness();
  witnessChipEl.textContent=`증인: ${w.name}`;

  /* ★ 이번 증인의 증거를 1회 섞어서 고정 */
  state.shuffledEvidence = shuffle([...w.evidence]);

  buildEvidenceList(); // 왼쪽 패널은 섞인 순서로 렌더링
  state.lineIdx = 0;
  state.cued = false; state.waitingForEvidence = false;
  state.allyFinished = false; state.heroMonologueShown = false;
  showTestimonyLine(0);

  const nextIdx = state.witnessIdx + 1;
  const trial = currentTrial();
  if(nextIdx < trial.witnesses.length){
    const n = state.trialIdx + 1, m = nextIdx + 1;
    preload(`/static/bg/사건${n}증인${m}.png`);
  }
}

function pressHint(){
  if(state.mode!=='testimony'){ showToast('증언 중에만 가능합니다.'); return; }
  if(typingLock){ showToast('대사가 끝나면 가능합니다.'); return; }
  if(state.cued && !state.heroMonologueShown){ showToast('[다음(N)]으로 독백을 먼저 보세요.'); return; }
  if(state.waitingForEvidence){ showToast('지금은 증거를 제시하세요 (E)'); return; }
  const hints=currentWitness().hint; const [sp,tx]=hints?.[0]||['변호사','(여기서 잡을 포인트가 있다.)'];
  setSpeaker(sp); typeText(tx, 34, true, sp);
  playBeep(660, .08, 0.12);
}

function openPresent(){
  if(state.mode!=='testimony'){ showToast('증언 중에만 가능합니다.'); return; }
  if(typingLock){ showToast('대사가 끝나면 증거를 제시하세요.'); return; }
  if(state.cued && !state.heroMonologueShown){ showToast('먼저 [다음(N)]으로 주인공 독백을 보세요.'); return; }

  dlgBody.innerHTML = '';

  /* ★ 매번 새로 섞지 않고, 증인 진입 때 고정한 순서를 사용 */
  const evs = state.shuffledEvidence.length ? state.shuffledEvidence : currentWitness().evidence;

  evs.forEach(ev=>{
    const card = document.createElement('div'); card.className='e-card';
    card.innerHTML = `<div><b>${ev.name}</b><div class="muted">${ev.desc}</div></div>`;
    const btn = document.createElement('button'); btn.textContent='이 증거 제시'; btn.className='good';
    btn.onclick = ()=> chooseEvidence(ev.name);
    card.appendChild(btn); dlgBody.appendChild(card);
  });

  dlg.showModal(); playBeep(480, .06, 0.10);
}
function closeDlg(){ dlg.close(); playBeep(300, .05, 0.08); }

function chooseEvidence(name){
  closeDlg();
  const w=currentWitness();
  if(name===w.correct){
    state.waitingForEvidence = false;
    playObjectionSfx(); showSplash(); shakeOnce();
    setSpeaker('변호사');
    typeText('잠깐!!! 그 증언은 성립하지 않습니다!', 40, true, '변호사');
    state.mode='rebuttal'; state.lineIdx=0;
    const [sp,tx]=w.rebuttal?.[0]||['변호사','잠깐!!!'];
    setTimeout(()=>{ setSpeaker(sp); typeText(tx, 30, true, sp); }, 520);
  }else{
    if(state.lives>0) state.lives -= 1;
    renderPenalty(); shakeOnce(); playBeep(220,.12,0.14);
    setSpeaker('판사');
    typeText('음… 그 증거는 현재의 증언을 뒤집기에는 부족합니다.', 26, true, '판사');
    if(state.lives<=0){
      setTimeout(()=>{
        setSpeaker('시스템');
        typeText('GAME OVER - 페널티가 바닥났습니다. 메뉴로 돌아가세요.', 26, false, '시스템');
        state.mode='over';
      }, 520);
    }
  }
}

function replay(){
  if(state.mode==='testimony'){
    if(typingLock){ showToast('대사가 끝나면 다시 보기 가능합니다.'); return; }
    if(state.cued && !state.heroMonologueShown){ showToast('먼저 [다음(N)]으로 독백을 보세요.'); return; }
    if(state.waitingForEvidence){ showToast('지금은 증거를 제시하세요 (E)'); return; }
    state.lineIdx=0; showTestimonyLine(0);
  } else { showToast('증언 중에만 가능합니다.'); }
}
function backToMenu(){
  document.body.classList.remove('ending');
  endingSplash.style.display='none';
  menuEl.style.display='grid'; appEl.style.display='none';
}

/* ---------- Keyboard ---------- */
window.addEventListener('keydown',(e)=>{
  ensureAudioCtx();
  if(appEl.style.display==='none'){
    if(e.key==='1') startTrial(0);
    if(e.key==='2') startTrial(1);
    if(e.key==='3') startTrial(2);
    return;
  }
  const k=e.key.toLowerCase();

  if(k==='h'){ pressHint(); return; }
  if(k==='e'){ openPresent(); return; }
  if(k==='r'){ replay(); return; }
  if(k==='n'){ nextLine(); return; }
  if(k==='f'){ portraitEl.classList.toggle('cover'); return; } // contain↔cover 수동 전환
});
</script>
</body>
</html>"""

@app.route("/")
def index():
    return render_template_string(HTML)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
