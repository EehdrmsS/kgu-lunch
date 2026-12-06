"""화면 흐름 검사 (Streamlit AppTest): 로그인한 척 세션을 넣고 홈 프로필 저장까지. 실행: python test_ui.py"""
import json
import os
import sys
import tempfile

os.environ["LUNCH_STATE"] = os.path.join(tempfile.mkdtemp(), "state.json")
os.environ["KAKAO_REST_KEY"] = "test-key"  # 로그인 링크만 만들고 카카오엔 안 붙음 (CI에도 키가 없으니 같은 화면으로 검사)
sys.path.insert(0, os.getcwd())
from streamlit.testing.v1 import AppTest
at = AppTest.from_file("app.py", default_timeout=60)
at.session_state["user"] = {"id": "k42", "nick": "카톡닉"}
at.run()
assert not at.exception, at.exception
md = " ".join(m.value for m in at.markdown)
assert "카톡닉" in md and "오늘 내 모집 0건" in md, md[:300]
# 홈은 허브 + 하위 화면: 타일 4개, 내 정보 화면으로 들어가 설정
assert {b.key for b in at.button} >= {"tile_학식", "tile_찾기", "tile_같이", "tile_인기", "rec_start", "home_me"}
for v in ("학식", "찾기", "같이", "인기"):
    at.button(key=f"tile_{v}").click(); at.run()
    assert not at.exception, (v, at.exception)
    at.button(key="home_back").click(); at.run()
# 제목 오른쪽 위 내 아이콘(이름 첫 글자)으로도 내 정보에 들어감
assert at.button(key="hdr_me").label == "카"
at.button(key="hdr_me").click(); at.run()
assert not at.exception and any(b.key == "home_back" for b in at.button)
at.button(key="home_back").click(); at.run()
at.button(key="home_me").click(); at.run()
f = next(x for x in at.text_input if x.label == "표시 이름")
f.input("동근")
next(x for x in at.text_input if x.label == "토스 아이디").input("dong")
next(x for x in at.selectbox if x.label == "기본 예산").select("8천원")
next(x for x in at.selectbox if x.label == "자주 가는 곳").select("정문")
next(x for x in at.radio if x.label == "기본 정산 방식").set_value("N빵")
next(x for x in at.text_input if x.label == "못 먹는 재료").input("해산물")
next(b for b in at.button if b.label == "저장").click()
at.run()
assert not at.exception, at.exception
st_ = json.load(open(os.environ["LUNCH_STATE"], encoding="utf-8"))
assert st_["profiles"]["k42"] == {"nick": "동근", "toss": "dong", "kakao": "", "split": "N빵",
                                 "budget": "8천원", "where": "정문", "avoid": "해산물"}, st_
# 저장한 취향이 추천·고르기 필터 기본값으로
assert at.session_state["rec_budget"] == "8천원" and at.session_state["pk_where"] == "정문"
assert at.session_state["rec_words"] == "해산물"
at.button(key="home_back").click(); at.run()
assert "토스 연결됨" in " ".join(m.value for m in at.markdown)
md = " ".join(m.value for m in at.markdown)
assert "동근" in md, md[:300]
# 로그아웃 상태: 로그인 안내 카드
at2 = AppTest.from_file("app.py", default_timeout=60); at2.run()
md = " ".join(m.value for m in at2.markdown)  # 로그아웃: 아래 로그인 카드 없이, 제목 옆 아이콘 + 처음 한 번 안내 말풍선
assert not at2.exception and "hdr-login" in md and "카카오톡으로 로그인하면" in md and "로그인이 필요해요" not in md
assert not any('class="kbtn"' in m.value for m in at2.markdown)
# 홈 추천받기: 질문에 칩·입력으로 하나씩 답하면 채팅처럼 쌓이고 추천 목록
at2.button(key="rec_start").click(); at2.run()
at2.pills(key="q_rec_how").set_value("가서 먹기"); at2.run()
at2.pills(key="q_rec_budget").set_value("1만원"); at2.run()
at2.pills(key="q_rec_where").set_value("전체"); at2.run()
at2.button(key="rec_next").click(); at2.run()  # 빼고 싶은 종류: 없어요
at2.text_input(key="q_words").input("해산물"); at2.run()
at2.button(key="rec_next").click(); at2.run()
assert not at2.exception, at2.exception
md = " ".join(m.value for m in at2.markdown)
assert "1만원 안에서" in md and "다 괜찮아요" in md and "해산물 빼고" in md and "추천 메뉴" in md, md[:400]
assert any(b.key and b.key.startswith("rec|") for b in at2.button)
# 배달로 다시: 예산·위치 질문은 건너뛰고 가게 종류 → 재료 → 2km 안 배달 가게 추천
at2.button(key="rec_again").click(); at2.run()
at2.pills(key="q_rec_how").set_value("배달"); at2.run()
assert not at2.exception, at2.exception
assert "가서 먹기" not in at2.pills(key="q_types_dl").options and "한식" in at2.pills(key="q_types_dl").options
at2.pills(key="q_types_dl").set_value(["중식"]); at2.run()
at2.button(key="rec_next").click(); at2.run()
at2.text_input(key="q_words").input("고기"); at2.run()
at2.button(key="rec_next").click(); at2.run()
assert not at2.exception, at2.exception
md = " ".join(m.value for m in at2.markdown)
assert "배달시킬래요" in md and "배달 추천" in md and "1만원 안에서" not in md, md[:400]
shops = [b for b in at2.button if b.key and b.key.startswith("recd|")]
assert shops and not any("고기" in b.label or "치킨" in b.label or "중국요리" in b.label for b in shops)
shops[0].click(); at2.run()
assert any("배달 주문" in str(x.proto) for x in at2.get("link_button"))
# 고르기에서 결정 → 홈 프로필에 식사 기록, 고르기에 '최근 간 곳 빼기'
at.radio(key="nav").set_value("고르기"); at.run()
at.button(key="mode_near").click(); at.run()
first = next(b for b in at.button if b.key and b.key.startswith("pk|"))
place = first.key[3:]
first.click(); at.run()
next(b for b in at.button if b.key == f"pk_ok|{place}").click(); at.run()
assert not at.exception, at.exception
assert any(x.label.startswith("최근 3일 간 곳 빼기") for x in at.toggle)
at.radio(key="nav").set_value("홈"); at.run()
assert "이번 주 1번 결정" in " ".join(m.value for m in at.markdown)

# 같이 먹기: 내 모집에서 메뉴 수정 (메뉴판에서 고르기)
import app as _app
_app.STATE_FILE = __import__("pathlib").Path(os.environ["LUNCH_STATE"])
_app.update_state(lambda s: _app.add_party(s, "t1", "k42", "버거&타코", "23:59", menu="", nick="동근"))
at.radio(key="nav").set_value("같이 먹기"); at.run()
assert not at.exception, at.exception
pick = at.multiselect(key="mm_t1")
pick.select(pick.options[0]); at.run()
at.button(key="ms_t1").click(); at.run()
assert not at.exception, at.exception
saved = json.load(open(os.environ["LUNCH_STATE"], encoding="utf-8"))["parties"][0]["members"][0]["menu"]
assert saved and saved in pick.options[0], (saved, pick.options[0])
# 초대 링크 없이 온 사람의 참여 요청 → 방장 수락
_app.update_state(lambda s: _app.request_join(s, "t1", "k77", "민수", ""))
at.run()
at.button(key="ok_t1_k77").click(); at.run()
assert not at.exception, at.exception
party = json.load(open(os.environ["LUNCH_STATE"], encoding="utf-8"))["parties"][0]
assert [m["name"] for m in party["members"]] == ["k42", "k77"] and party["pending"] == []
# 방장: 결제 담당자 넘기기
sel = at.selectbox(key="payer_t1")
sel.select(next(o for o in sel.options if o.startswith("민수"))); at.run()
assert not at.exception, at.exception
assert json.load(open(os.environ["LUNCH_STATE"], encoding="utf-8"))["parties"][0]["payer"] == "k77"

at.radio(key="nav").set_value("홈"); at.run()
# 송금 계좌: 방금 카카오로 로그인한 세션만 등록 → 이 브라우저에선 전체 번호, 다른 브라우저(세션)에선 가림
at.session_state["fresh_login"] = True
at.run()
at.button(key="home_me").click(); at.run()  # 계좌는 홈 → 내 정보 화면에
at.text_input(key="ac_num").input("3333-01-2345678")
at.text_input(key="ac_holder").input("동근")
next(b for b in at.button if b.label == "계좌 저장").click(); at.run()
assert not at.exception, at.exception
raw = open(os.environ["LUNCH_STATE"], encoding="utf-8").read()
assert "3333012345678" not in raw and '"last4": "5678"' in raw  # 저장은 암호화
assert "3333012345678" in " ".join(m.value for m in at.markdown)  # 등록한 세션(브라우저)에선 보임
other = AppTest.from_file("app.py", default_timeout=60)
other.session_state["user"] = {"id": "k42", "nick": "동근"}
other.run()
other.button(key="home_me").click(); other.run()
md_other = " ".join(m.value for m in other.markdown)
assert "****5678" in md_other and "3333012345678" not in md_other  # 다른 브라우저는 가림

# 내 정보 삭제: 체크해야 버튼이 눌리고, 누르면 프로필 삭제 + 로그아웃
next(x for x in at.checkbox if x.key == "del_me_sure").check()
at.run()
next(b for b in at.button if b.label == "내 정보 삭제하고 로그아웃").click()
at.run()
assert not at.exception, at.exception
assert "k42" not in json.load(open(os.environ["LUNCH_STATE"], encoding="utf-8")).get("profiles", {})
assert "user" not in at.session_state and "hdr-login" in " ".join(m.value for m in at.markdown) and not any(b.key == "hdr_me" for b in at.button)

# 고르기: 20곳씩 보여주고 '더 보기'
at2.radio(key="nav").set_value("고르기")
at2.run()
assert not at2.exception, at2.exception
# 첫 화면은 '근처에서 먹어요 / 오늘은 배달' 두 장 → 배달: 3km 안 음식점, 거리·랜덤
assert {b.key for b in at2.button} >= {"mode_near", "mode_dl"}
at2.button(key="mode_dl").click(); at2.run()
assert not at2.exception, at2.exception
assert "오늘은 배달" in " ".join(m.value for m in at2.markdown) and any(b.key == "dl_more" for b in at2.button)
at2.button(key="dl_rand").click(); at2.run()
assert "오늘은 이거 시켜요" in " ".join(m.value for m in at2.markdown)
# 배달도 미니게임이 기본: 켜는 스위치 없이 게임 칩이 바로
assert not any(t.key == "dlg_on" for t in at2.toggle) and at2.radio(key="dlg_kind").options == _app.GAMES
at2.button(key="mode_back_dl").click(); at2.run()
at2.button(key="mode_near").click(); at2.run()
# 근처: 미니게임 후보 8곳이 바로 + 게임 바꾸기
for g in ("사다리타기", "해적룰렛"):
    at2.radio(key="pkg_kind").set_value(g); at2.run()
    assert not at2.exception, at2.exception
# 식당 하나를 펼치면 그 안에서 메뉴도 게임으로
first = next(b for b in at2.button if b.key and b.key.startswith("pk|"))
first.click(); at2.run()
at2.toggle(key="pkm_on").set_value(True); at2.run()
assert not at2.exception, at2.exception
assert all(n in at2.session_state["pkm_sig"] for n in at2.session_state["pkm_pool"])
at2.toggle(key="pkm_on").set_value(False); at2.run()
assert len(at2.session_state["pkg_pool"]) == 8 and any(b.key == "pkg_reroll" for b in at2.button)
# 후보 추가: 꽉 찬 8곳에 직접 적은 이름 넣기 → 맨 앞 후보가 빠지고, 바꾸기를 눌러도 직접 넣은 건 남음
ms = at2.multiselect(key="pkg_pool")
old = list(ms.value)
ms.set_value(old + ["엄마집밥"]); at2.run()
assert not at2.exception, at2.exception
assert at2.session_state["pkg_pool"] == old[1:] + ["엄마집밥"] and "엄마집밥" in at2.session_state["pkg_free"]
at2.button(key="pkg_reroll").click(); at2.run()
assert at2.session_state["pkg_pool"][0] == "엄마집밥" and len(at2.session_state["pkg_pool"]) == 8
# 조건에 맞는 곳 전부에서 뽑기: 후보 칸 대신 안내만, 직접 넣은 후보도 함께
at2.toggle(key="pkg_all").set_value(True); at2.run()
assert not at2.exception, at2.exception
assert not any(m.key == "pkg_pool" for m in at2.multiselect)
assert any("모두 같은 확률" in c.value for c in at2.caption)
at2.toggle(key="pkg_all").set_value(False); at2.run()
assert "엄마집밥" in at2.session_state["pkg_pool"]
more = [b for b in at2.button if b.label.startswith("더 보기")]
assert more and sum(bool(b.key) and b.key.startswith("pk|") for b in at2.button) == 20
more[0].click()
at2.run()
assert sum(bool(b.key) and b.key.startswith("pk|") for b in at2.button) > 20
# 지도 메뉴판: 푸드코트면 '이 코너에서 / 푸드코트 전체' 범위를 골라 메뉴 돌리기
court = next(r["court"] for r in _app.DATA["restaurants"] if r.get("court"))
at2.radio(key="nav").set_value("지도"); at2.run()
at2.selectbox(key="map_sel").set_value(court); at2.run()
at2.toggle(key="mapm_on").set_value(True); at2.run()
assert not at2.exception, at2.exception
one = set(at2.session_state["mapm_sig"])
at2.radio(key="mapm_scope").set_value("푸드코트 전체"); at2.run()
assert not at2.exception, at2.exception
wide = set(at2.session_state["mapm_sig"])
assert one < wide and len({i.split("|")[0] for i in wide}) > 1  # 여러 코너 메뉴가 후보로
assert set(at2.session_state["mapm_pool"]) <= wide
# 초대 링크로 비회원 입장: 로그인/비회원 선택 → 이름만 정하고 → 메뉴 골라 참여
_app.update_state(lambda s: _app.add_party(s, "g1", "k500", "버거&타코", "23:59", nick="방장"))
at3 = AppTest.from_file("app.py", default_timeout=60)
at3.query_params["party"] = "g1"
at3.run()
assert not at3.exception, at3.exception
md = " ".join(m.value for m in at3.markdown)
assert "님이 초대했어요" in md and "카카오로 로그인" in md and "비회원으로 참여" in md
next(x for x in at3.text_input if x.placeholder == "친구들이 알아볼 이름").input("손님")
next(b for b in at3.button if b.label == "이 이름으로 들어가기").click(); at3.run()
assert not at3.exception, at3.exception
assert at3.session_state["user"]["guest"] and at3.session_state["user"]["nick"] == "손님"
next(b for b in at3.button if b.label == "손님(으)로 참여하기").click(); at3.run()
party = next(p for p in json.load(open(os.environ["LUNCH_STATE"], encoding="utf-8"))["parties"] if p["id"] == "g1")
assert [m["nick"] for m in party["members"]] == ["방장", "손님"] and party["members"][1]["name"].startswith("g")
print("apptest ok")
