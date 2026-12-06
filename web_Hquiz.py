from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any

import streamlit as st

# 관리자 수신 이메일 및 Formspree 엔드포인트 설정
TARGET_EMAIL = "kimyigang0125@gmail.com"
FORMSPREE_ENDPOINT = "https://formspree.io/f/myejyjvw"

# 비상 역사 2 (명나라 ~ 제2차 세계대전, 사파비 왕조 제외) 50문항 데이터 (문항당 2점, 총 100점)
QUIZ_DATA: list[dict[str, Any]] = [
    {
        "topic": "명나라의 건국과 통치 체제",
        "question": "명나라 태조 홍무제(주원장)가 황제권을 강화하고 농촌 사회를 안정시키기 위해 실시한 정책으로 옳은 것은?",
        "options": [
            "재상제를 폐지하고 이갑제를 실시하여 향촌의 조세 징수와 치안을 담당하게 했다.",
            "과거제를 영구히 폐지하고 만주족 귀족에게만 지방 통치권을 부여했다.",
            "수도를 베이징으로 옮기고 정화의 대규모 해외 원정을 일곱 차례 파견했다.",
            "모든 조세를 은으로 통일해 납부하게 하는 지정은제를 전국에 공포했다.",
        ],
        "answer_index": 0,
        "rationale": "홍무제는 중서성과 재상제를 폐지하여 황제 독재권을 확립하고, 향촌 통제를 위해 이갑제를 정비했습니다.",
    },
    {
        "topic": "명나라의 대외 팽창과 조세 개혁",
        "question": "명나라 영락제 시기의 대외 정책과 명 후기 경제 변화에 대한 설명으로 가장 알맞은 것은?",
        "options": [
            "정화의 대원정을 통해 조공 질서를 확대했고, 후기에는 은 유입 증가로 일조편법이 시행되었다.",
            "베이징을 버리고 난징으로 천도했으며, 해상 무역을 전면 개방하여 지정은제를 실시했다.",
            "몽골의 침입을 막기 위해 만리장성을 허물고 북방 유목 민족과 자유 무역을 체결했다.",
            "유럽 선교사들의 포교를 금지하고 마테오 리치를 추방하여 서양 학문 유입을 차단했다.",
        ],
        "answer_index": 0,
        "rationale": "영락제는 베이징 천도와 정화의 원정으로 국력을 과시했고, 명 후기 장거정은 세금을 은으로 통합 납부하는 일조편법을 시행했습니다.",
    },
    {
        "topic": "청나라의 성립과 한족 통치",
        "question": "청나라가 다수의 한족을 효율적으로 지배하기 위해 펼친 강온 양면책으로 옳은 것은?",
        "options": [
            "변발과 호복을 강요하는 한편 한족 지식인을 관료로 등용하고 대규모 서적 편찬 사업을 벌였다.",
            "한족의 과거 응시를 금지하고 모든 관직을 팔기군 출신 만주족에게만 배분했다.",
            "사상 통제를 위해 사고전서와 강희자전을 모두 불태우고 한자 사용을 금지했다.",
            "삼번의 난을 진압한 뒤 화남 지방의 자치권을 인정해 한족 왕조의 부활을 허용했다.",
        ],
        "answer_index": 0,
        "rationale": "청나라는 만주족 풍습(변발·호복) 강요와 사상 통제라는 강경책과 함께 한족 사대부를 등용하고 편찬 사업을 추진하는 회유책을 병행했습니다.",
    },
    {
        "topic": "명·청 시대의 사회와 문화",
        "question": "명·청 시대 사회·경제와 문화의 특징으로 가장 알맞은 것은?",
        "options": [
            "신사층이 향촌 사회의 지배층으로 성장했고, 서민 문화가 발달하여 백화 소설이 유행했다.",
            "양반과 문벌 귀족이 독점하는 시가 유행하면서 구어체 소설과 경극은 탄압받았다.",
            "창장강 하류 지역의 농업이 쇠퇴하면서 상공업 도시와 상인 집단이 소멸했다.",
            "천공개물과 본초강목 같은 실용 학문 서적의 출판이 법으로 전면 금지되었다.",
        ],
        "answer_index": 0,
        "rationale": "명·청 시대에는 과거 합격자와 퇴직 관료 등으로 구성된 신사층이 향촌을 주도했으며, 도시 발달과 함께 서유기·홍루몽 같은 서민 문화가 발전했습니다.",
    },
    {
        "topic": "동서 문화 교류와 예수회 선교사",
        "question": "명·청 교체기 중국에 들어온 유럽 예수회 선교사들의 활동으로 옳은 것은?",
        "options": [
            "마테오 리치는 곤여만국전도를 제작하여 중국인의 중화적 세계관에 변화를 주었다.",
            "아담 샬은 서양의 기독교 교리만을 전파하고 천문·역법 연구는 일절 거부했다.",
            "카스틸리오네는 중국의 전통 수묵화 기법만을 고집하여 서양 원근법을 배제했다.",
            "선교사들은 청나라 정부의 쇄국 정책에 반발해 무력 반란을 일으켰다.",
        ],
        "answer_index": 0,
        "rationale": "마테오 리치는 세계 지도인 곤여만국전도를 제작하고 기하원본을 번역하는 등 서양 과학 기술을 소개했습니다.",
    },
    {
        "topic": "오스만 제국의 발전과 통치",
        "question": "동유럽에서 서아시아, 북아프리카에 이르는 대제국을 건설한 오스만 제국의 통치 방식으로 옳은 것은?",
        "options": [
            "인두세(지즈야)를 내는 조건으로 비이슬람교도의 자치 공동체(밀레트)와 신앙을 인정했다.",
            "정복한 모든 지역의 기독교도와 유대교도에게 이슬람교 개종을 강제하며 처형했다.",
            "메메트 2세는 비잔티움 제국에 패배한 뒤 아나톨리아 반도로 영토가 축소되었다.",
            "술탄의 친위 부대인 예니체리를 폐지하고 유럽 용병만으로 군대를 편성했다.",
        ],
        "answer_index": 0,
        "rationale": "오스만 제국은 관용 정책을 펼쳐 이슬람교 외 다른 종교 공동체(밀레트)가 세금을 내면 자체적인 종교·교육·사법 자치를 누리게 했습니다.",
    },
    {
        "topic": "오스만 제국의 전성기와 문화",
        "question": "16세기 오스만 제국의 전성기를 이끈 술탄 쉴레이만 1세의 업적으로 알맞은 것은?",
        "options": [
            "지중해 해상권을 장악하고 법전을 정비했으며 빈을 포위 공격하며 세력을 넓혔다.",
            "콘스탄티노폴리스를 처음으로 함락해 수도를 이스탄불로 옮겼다.",
            "성 소피아 성당을 파괴하고 유럽과의 모든 교역로를 완전히 봉쇄했다.",
            "동서 중계 무역의 주도권을 포르투갈에 넘겨주고 대서양 항로를 개척했다.",
        ],
        "answer_index": 0,
        "rationale": "쉴레이만 1세는 헝가리를 정복하고 오스트리아 빈을 포위했으며, 지중해 제해권을 장악하고 법전을 정비해 오스만 제국의 최전성기를 열었습니다.",
    },
    {
        "topic": "무굴 제국의 통치와 문화",
        "question": "인도의 무굴 제국 시기에 나타난 정책과 문화적 특징으로 가장 알맞은 것은?",
        "options": [
            "아크바르 황제는 비이슬람교도에 대한 인두세를 폐지하고 힌두교도를 관료로 등용했다.",
            "아우랑제브 황제는 힌두 사원을 보호하고 모든 종교에 대한 관용 정책을 강화했다.",
            "이슬람 문화와 힌두 문화가 철저히 분리되면서 우르두어나 타지마할은 등장하지 않았다.",
            "샤자한은 비이슬람교도에 대한 인두세를 부활시켜 힌두교도의 반발을 무마했다.",
        ],
        "answer_index": 0,
        "rationale": "아크바르 황제는 종교 관용 정책으로 제국을 통합했고, 무굴 시대에는 힌두와 이슬람 문화가 융합된 타지마할과 우르두어가 발달했습니다.",
    },
    {
        "topic": "에도 막부의 성립과 체제",
        "question": "일본 에도 막부가 다이묘(지방 영주)를 통제하기 위해 실시한 제도로 옳은 것은?",
        "options": [
            "산킨코타이(참근교대) 제도를 통해 다이묘가 주기적으로 에도에 머물게 했다.",
            "폐번치현을 단행하여 전국의 번을 없애고 중앙에서 지사를 파견했다.",
            "신분제를 폐지하여 농민과 상인도 자유롭게 무사 계급이 될 수 있게 했다.",
            "모든 다이묘에게 서양 선박 건조와 해외 자유 무역을 의무화했다.",
        ],
        "answer_index": 0,
        "rationale": "도쿠가와 이에야스가 연 에도 막부는 다이묘의 처자를 에도에 두고 다이묘가 번갈아 왕래하게 하는 산킨코타이 제도로 반란을 예방했습니다.",
    },
    {
        "topic": "에도 막부의 대외 교류와 문화",
        "question": "에도 막부 시기 일본의 대외 관계와 사회·문화에 대한 설명으로 알맞은 것은?",
        "options": [
            "크리스트교를 금지하고 나가사키의 데지마를 통해 네덜란드와 제한적으로 교역했다.",
            "포르투갈과 에스파냐 상인에게 전국 모든 항구를 개방하여 자유 무역을 허용했다.",
            "조닌(도시 상공업자) 계층이 몰락하면서 가부키와 우키요에가 자취를 감추었다.",
            "네덜란드 학문(난학) 연구를 전면 금지해 서양 의학과 천문학 도입을 막았다.",
        ],
        "answer_index": 0,
        "rationale": "에도 막부는 크리스트교를 탄압하고 쇄국 정책을 펼쳤으나, 나가사키의 인공섬 데지마를 통해 네덜란드·중국 상인과 제한적 무역을 이어갔습니다.",
    },
    {
        "topic": "신항로 개척과 대서양 무역",
        "question": "15세기 말~16세기 유럽의 신항로 개척이 가져온 세계사적 변화로 가장 알맞은 것은?",
        "options": [
            "무역의 중심지가 지중해에서 대서양으로 이동하고 아메리카의 은이 유럽과 아시아로 유입되었다.",
            "아메리카 원주민 인구가 급증하면서 유럽 국가들이 아메리카의 식민지로 전락했다.",
            "오스만 제국과 이탈리아 상인들이 향신료 무역의 독점적 이익을 더욱 확대했다.",
            "유럽의 물가가 크게 하락하면서 봉건 영주들의 지대 수입이 급격히 늘어났다.",
        ],
        "answer_index": 0,
        "rationale": "신항로 개척 이후 대서양 삼각 무역이 활발해졌고, 아메리카의 은 유입으로 유럽에서는 물가가 오르는 가격 혁명과 상업 혁명이 일어났습니다.",
    },
    {
        "topic": "절대 왕정의 특징",
        "question": "16~18세기 서유럽 절대 왕정을 뒷받침한 사상과 경제 정책의 연결로 옳은 것은?",
        "options": [
            "왕권신수설과 중상주의 정책을 바탕으로 관료제와 상비군을 유지했다.",
            "사회계약설과 자유방임주의를 내세워 왕권을 제한하고 의회 주권을 확립했다.",
            "삼권분립론과 중농주의를 채택하여 상공업 보호와 식민지 쟁탈전을 포기했다.",
            "인민주권론과 계획 경제를 도입해 신분제 특권을 완전히 철폐했다.",
        ],
        "answer_index": 0,
        "rationale": "절대 군주는 왕의 권력이 신에게서 나왔다는 왕권신수설을 내세웠고, 국가의 부를 늘리기 위해 수입을 억제하고 수출을 장려하는 중상주의를 추진했습니다.",
    },
    {
        "topic": "서유럽과 동유럽의 절대 왕정",
        "question": "절대 왕정 시기의 주요 군주와 업적이 바르게 연결된 것은?",
        "options": [
            "프랑스 루이 14세 - 베르사유 궁전을 짓고 콜베르를 등용해 중상주의를 추진했다.",
            "에스파냐 펠리페 2세 - 무적함대를 이끌고 영국을 정복하여 대서양 제해권을 영구히 차지했다.",
            "영국 엘리자베스 1세 - 의회를 해산하고 왕권신수설을 강요하다 청교도 혁명으로 처형되었다.",
            "러시아 표트르 대제 - 서유럽 문물 수용을 거부하고 수도를 모스크바에서 키이우로 옮겼다.",
        ],
        "answer_index": 0,
        "rationale": "루이 14세는 '짐이 곧 국가다'라고 말하며 중앙 집권을 강화했고, 베르사유 궁전을 건립하며 강력한 절대 왕정을 구축했습니다.",
    },
    {
        "topic": "과학 혁명과 계몽사상",
        "question": "16~17세기 과학 혁명과 18세기 계몽사상에 대한 설명으로 옳은 것은?",
        "options": [
            "갈릴레이와 뉴턴 등의 과학적 성과는 이성으로 사회를 개혁하려는 계몽사상에 영향을 주었다.",
            "코페르니쿠스는 천동설을 증명하여 중세 교회의 우주관을 더욱 공고히 했다.",
            "몽테스키외와 루소는 절대 군주의 독재를 정당화하기 위해 왕권신수설을 체계화했다.",
            "계몽사상가들은 백과전서 편찬을 반대하며 미신과 전통적 권위의 보존을 주장했다.",
        ],
        "answer_index": 0,
        "rationale": "자연 세계를 합리적 법칙으로 이해한 과학 혁명은 인간 사회 역시 이성과 진보의 원리로 개선할 수 있다는 계몽사상의 토대가 되었습니다.",
    },
    {
        "topic": "영국의 청교도 혁명과 명예혁명",
        "question": "17세기 영국 혁명의 전개 과정을 시간 순서대로 바르게 나열한 것은?",
        "options": [
            "권리 청원 제출 -> 크롬웰의 공화정 수립 -> 명예혁명 -> 권리장전 승인",
            "명예혁명 -> 권리장전 승인 -> 권리 청원 제출 -> 크롬웰의 공화정 수립",
            "권리장전 승인 -> 크롬웰의 공화정 수립 -> 권리 청원 제출 -> 명예혁명",
            "크롬웰의 공화정 수립 -> 권리 청원 제출 -> 권리장전 승인 -> 명예혁명",
        ],
        "answer_index": 0,
        "rationale": "의회의 권리 청원 제출 후 내전이 일어나 크롬웰의 공화정이 수립되었고, 왕정복고 이후 명예혁명과 권리장전 승인을 통해 입헌 군주제의 토대가 마련되었습니다.",
    },
    {
        "topic": "미국 독립 혁명",
        "question": "미국 독립 혁명의 전개와 의의에 대한 설명으로 가장 알맞은 것은?",
        "options": [
            "영국의 중상주의적 과세에 반발해 일어났으며, 세계 최초의 민주 공화국과 삼권분립 헌법을 탄생시켰다.",
            "보스턴 차 사건 이후 프랑스와 에스파냐가 영국 편에 참전하면서 식민지 군대가 패배했다.",
            "독립 선언문에는 국민 주권과 저항권이 부정되고 영국 국왕에 대한 충성 맹세가 담겼다.",
            "독립 직후 연방 헌법을 제정하여 흑인 노예 제도를 즉시 폐지하고 모든 성인에게 투표권을 주었다.",
        ],
        "answer_index": 0,
        "rationale": "미국은 '대표 없는 곳에 과세할 수 없다'며 영국에 맞섰고, 독립 후 제정된 연방 헌법은 국민 주권과 삼권분립의 원칙을 구현했습니다.",
    },
    {
        "topic": "프랑스 혁명의 발발과 전개",
        "question": "프랑스 혁명 과정에서 있었던 사건과 그 내용이 바르게 연결된 것은?",
        "options": [
            "국민 의회 - 테니스코트의 서약을 맺고 인간과 시민의 권리 선언을 발표했다.",
            "삼부회 - 제1·2신분의 양보로 머릿수 표결 방식이 즉시 채택되어 평화롭게 개혁되었다.",
            "국민 공회 - 입헌 군주제를 유지하며 루이 16세의 절대 권력을 다시 복원했다.",
            "로베스피에르 - 공포 정치를 폐지하고 모든 가격 통제와 징병제를 철회했다.",
        ],
        "answer_index": 0,
        "rationale": "구제도의 모순 속 제3신분 대표들은 국민 의회를 결성해 테니스코트의 서약을 맺었고, 바스티유 감옥 습격 이후 인간과 시민의 권리 선언을 채택했습니다.",
    },
    {
        "topic": "나폴레옹 시대와 빈 체제",
        "question": "나폴레옹의 통치와 몰락 이후 수립된 빈 체제에 대한 설명으로 옳은 것은?",
        "options": [
            "나폴레옹 법전을 편찬해 혁명 이념을 유럽에 전파했고, 몰락 후 빈 회의로 보수적 질서가 복원되었다.",
            "나폴레옹은 대륙 봉쇄령을 통해 영국을 굴복시키고 러시아 원정에 대성공을 거두었다.",
            "메테르니히가 주도한 빈 회의는 유럽 각국의 자유주의와 민족주의 운동을 적극 지원했다.",
            "빈 체제는 그리스의 독립과 독일·이탈리아의 통일을 완성하며 20세기까지 유지되었다.",
        ],
        "answer_index": 0,
        "rationale": "나폴레옹은 법 앞의 평등과 사유 재산을 보장한 나폴레옹 법전을 제정했으나 무리한 원정으로 몰락했고, 이후 메테르니히 주도의 빈 체제가 성립했습니다.",
    },
    {
        "topic": "19세기 자유주의와 민족주의 확산",
        "question": "19세기 유럽의 자유주의 운동과 이탈리아·독일 통일에 대한 설명으로 알맞은 것은?",
        "options": [
            "프랑스 7월 혁명과 2월 혁명은 유럽 각국에 영향을 주었고, 독일은 비스마르크의 철혈 정책으로 통일되었다.",
            "영국 차티스트 운동은 귀족의 토지 독점을 강화하기 위해 노동자들의 선거권 확대를 반대했다.",
            "이탈리아는 오스트리아의 지원 아래 가리발디가 북부를 통일하며 평화적으로 건국되었다.",
            "비스마르크는 의회 민주주의와 평화 협상만을 고집하여 프로이센-프랑스 전쟁을 피했다.",
        ],
        "answer_index": 0,
        "rationale": "프랑스 혁명의 여파는 유럽 전역으로 확산되었으며, 이탈리아는 카보우르와 가리발디의 활약, 독일은 비스마르크의 철혈 정책을 통해 통일을 이루었습니다.",
    },
    {
        "topic": "미국 남북 전쟁과 발전",
        "question": "19세기 후반 미국 남북 전쟁의 원인과 결과로 가장 알맞은 것은?",
        "options": [
            "노예제 문제와 보호 무역·자유 무역 대립으로 발생했으며, 북부 승리로 연방 유지와 노예 해방이 이루어졌다.",
            "남부 연합이 대농장 경제와 노예제 폐지를 주장하며 북부의 산업 자본가들에게 선전 포고했다.",
            "링컨 대통령의 게티즈버그 연설 이후 남부군이 워싱턴을 점령해 미합중국이 두 나라로 분열되었다.",
            "전쟁 이후 대륙 횡단 철도 건설이 중단되면서 미국 경제가 장기간 침체에 빠졌다.",
        ],
        "answer_index": 0,
        "rationale": "상공업 중심의 북부와 플랜테이션 농업·노예제 중심의 남부가 충돌한 남북 전쟁은 북부의 승리로 끝나면서 노예 해방과 급속한 산업 발전의 계기가 되었습니다.",
    },
    {
        "topic": "영국 산업 혁명의 전개",
        "question": "18세기 후반 영국에서 시작된 산업 혁명의 과정으로 옳은 것은?",
        "options": [
            "면직물 공업의 기계화와 제임스 와트의 증기 기관 개량으로 공장제 기계 공업이 확립되었다.",
            "모직물 공업이 쇠퇴하면서 수공업 중심의 가내 공업 체제로 되돌아갔다.",
            "증기 기관차와 증기선의 발명이 지연되어 원료와 상품의 대량 운송이 불가능했다.",
            "자본주의가 붕괴하고 국가가 모든 생산 수단을 소유하는 사회주의 경제가 자리 잡았다.",
        ],
        "answer_index": 0,
        "rationale": "방적기·방직기 발명과 증기 기관의 동력 활용은 공장제 기계 공업을 정착시켰고, 교통·통신의 혁명적 발전을 이끌었습니다.",
    },
    {
        "topic": "산업 혁명의 사회 문제와 사상",
        "question": "산업 혁명 이후 나타난 사회 문제와 이에 대한 대응으로 가장 알맞은 것은?",
        "options": [
            "저임금과 열악한 노동 환경에 반발해 러다이트 운동이 일어났고, 빈부 격차 해결을 위한 사회주의가 등장했다.",
            "도시로 인구가 몰리면서 주택·위생 환경이 완벽히 개선되고 아동 노동이 즉시 사라졌다.",
            "마르크스와 엥겔스는 자본가 계급의 이윤 추구를 옹호하며 노동조합 결성을 금지하자고 주장했다.",
            "산업 자본가들은 노동자의 파업권을 적극 보장하기 위해 스스로 공장법을 제정했다.",
        ],
        "answer_index": 0,
        "rationale": "기계 파괴 운동인 러다이트 운동과 노동조합 결성, 그리고 자본주의의 모순을 비판하며 생산 수단의 공동 소유를 주장한 사회주의 사상이 등장했습니다.",
    },
    {
        "topic": "제국주의의 등장 배경",
        "question": "19세기 후반 서구 열강이 제국주의 정책을 본격화한 배경으로 옳지 않은 것은?",
        "options": [
            "산업 혁명이 종결되면서 원료 공급지와 상품 판매 시장의 필요성이 완전히 사라졌다.",
            "독점 자본주의의 발달로 잉여 자본을 투자할 해외 식민지 확보 경쟁이 치열해졌다.",
            "배타적 민족주의가 강화되면서 식민지 확장을 국가의 위신과 연결하는 분위기가 퍼졌다.",
            "사회 진화론이 인종적 우월감과 결합하여 약소국 지배를 정당화하는 논리로 악용되었다.",
        ],
        "answer_index": 0,
        "rationale": "독점 자본주의 단계에 접어든 열강은 과잉 생산된 상품 시장과 값싼 원료 공급지, 자본 투자처를 확보하기 위해 식민지 쟁탈전에 나섰습니다.",
    },
    {
        "topic": "열강의 아프리카 분할",
        "question": "19세기 후반 열강의 아프리카 분할에 대한 설명으로 가장 알맞은 것은?",
        "options": [
            "영국은 종단 정책, 프랑스는 횡단 정책을 추진하다 파쇼다에서 충돌했으며 에티오피아 등은 독립을 지켰다.",
            "아프리카의 모든 국가가 유럽 열강의 침략을 물리치고 완전한 자주독립을 유지했다.",
            "베를린 회의에서 유럽 열강은 아프리카 원주민의 자치권을 보장하고 식민지 개척을 중단하기로 합의했다.",
            "독일과 벨기에는 아프리카 진출을 포기하고 아메리카 대륙 식민지 건설에만 집중했다.",
        ],
        "answer_index": 0,
        "rationale": "영국(카이로~케이프타운)과 프랑스(알제리~마다가스카르)는 파쇼다 사건에서 충돌했고, 에티오피아와 라이베리아를 제외한 아프리카 대부분이 분할되었습니다.",
    },
    {
        "topic": "열강의 아시아·태평양 침략",
        "question": "19세기 후반~20세기 초 열강의 아시아 및 태평양 분할에 대한 설명으로 옳은 것은?",
        "options": [
            "프랑스는 베트남·캄보디아 등을 묶어 프랑스령 인도차이나 연방을 수립했고, 미국은 필리핀을 차지했다.",
            "네덜란드는 인도 전역을 식민지로 삼았고, 영국은 인도네시아 제도를 장악했다.",
            "타이(시암)는 영국의 보호국으로 전락하여 아시아에서 식민지가 되지 않은 나라는 하나도 없었다.",
            "독일은 태평양 진출에 실패하여 마셜 제도나 뉴기니 일부를 전혀 확보하지 못했다.",
        ],
        "answer_index": 0,
        "rationale": "프랑스는 인도차이나 반도를 장악했고, 미국은 에스파냐와의 전쟁에서 승리해 필리핀을 식민지로 삼았으며, 타이는 완충 지대로서 독립을 유지했습니다.",
    },
    {
        "topic": "아편 전쟁과 난징 조약",
        "question": "제1차 아편 전쟁(1840~1842)과 그 결과 체결된 난징 조약의 내용으로 옳은 것은?",
        "options": [
            "임칙서의 아편 단속을 구실로 영국이 침략했으며, 청은 홍콩 할양과 5개 항구 개항에 합의했다.",
            "청나라가 영국 함대를 격파하고 공행 무역 제도를 유지하며 아편 수입을 완전히 근절했다.",
            "베이징에 외국 공사관을 상주시키고 크리스트교 포교의 자유를 인정하는 내용이 담겼다.",
            "영국은 난징 조약 이후 최혜국 대우와 영사 재판권을 포기하고 청과 대등한 외교를 맺었다.",
        ],
        "answer_index": 0,
        "rationale": "삼각 무역으로 은이 유출되자 청은 임칙서를 보내 아편을 몰수·폐기했고, 이에 영국이 일으킨 아편 전쟁 결과 불평등 조약인 난징 조약이 체결되었습니다.",
    },
    {
        "topic": "제2차 아편 전쟁과 베이징 조약",
        "question": "제2차 아편 전쟁(1856~1860)과 베이징 조약의 결과로 가장 알맞은 것은?",
        "options": [
            "외국 공사의 베이징 상주와 크리스트교 포교가 허용되었고, 러시아는 중재 대가로 연해주를 차지했다.",
            "청나라가 영국과 프랑스에 승리하여 기존 난징 조약의 불평등 조항을 모두 폐기했다.",
            "일본이 청나라를 도와 영국군을 물리치고 타이완과 랴오둥반도를 할양받았다.",
            "수출입 관세 자주권을 회복하고 외국인의 중국 내륙 여행이 전면 금지되었다.",
        ],
        "answer_index": 0,
        "rationale": "애로호 사건 등을 계기로 발발한 제2차 아편 전쟁 결과 톈진·베이징 조약이 체결되었고, 러시아는 연해주를 얻어 한반도와 국경을 접하게 되었습니다.",
    },
    {
        "topic": "태평천국 운동",
        "question": "홍수전이 이끈 태평천국 운동의 주장과 좌절 원인으로 알맞은 것은?",
        "options": [
            "토지 균분과 남녀평등, '멸만흥한'을 내세웠으나 지도부 내분과 청·서양 연합군의 공격으로 진압되었다.",
            "청 왕조를 수호하고 서양의 근대 무기와 공장을 적극 도입하자고 주장하며 일어난 운동이다.",
            "증국번과 이홍장이 이끈 한인 의용군의 지원을 받아 베이징을 점령하고 청을 멸망시켰다.",
            "열강의 이권 침탈에 맞서 '부청멸양'을 외치며 외국 공사관을 포위 공격했다.",
        ],
        "answer_index": 0,
        "rationale": "태평천국 운동은 천조전무제도를 통해 토지 균분과 신분·남녀평등을 내세웠으나 내부 권력 다툼과 향용·상승군의 공격으로 좌절되었습니다.",
    },
    {
        "topic": "양무운동과 변법자강 운동",
        "question": "19세기 후반 중국의 근대화 운동인 양무운동과 변법자강 운동을 비교한 설명으로 옳은 것은?",
        "options": [
            "양무운동은 중체서용을 바탕으로 군수 공업 육성에 치중했고, 변법자강 운동은 입헌 군주제 등 제도 개혁을 추구했다.",
            "양무운동은 메이지 유신을 모델로 의회 개설을 추진했고, 변법자강 운동은 무기 도입만을 강조했다.",
            "변법자강 운동은 서태후의 적극적인 지지 아래 성공하여 청나라의 입헌 헌법이 정착되었다.",
            "양무운동은 청일 전쟁에서 일본에 대승을 거두며 그 성과를 전 세계에 입증했다.",
        ],
        "answer_index": 0,
        "rationale": "양무운동은 청일 전쟁 패배로 한계를 드러냈고, 이후 캉유웨이·량치차오 등이 서양의 정치·법 제도까지 받아들이려는 변법자강 운동을 추진했으나 보수파의 반발로 실패했습니다.",
    },
    {
        "topic": "의화단 운동과 신해혁명",
        "question": "20세기 초 중국에서 일어난 의화단 운동과 신해혁명에 대한 설명으로 가장 알맞은 것은?",
        "options": [
            "의화단 운동은 '부청멸양'을 내세웠고, 쑨원의 삼민주의를 바탕으로 일어난 신해혁명으로 중화민국이 수립되었다.",
            "신축조약 체결 이후 8개국 연합군이 철수하면서 청나라의 자주권이 완전히 회복되었다.",
            "쑨원은 청 왕조의 전제 정치를 유지하면서 만주족 황제의 권력을 강화하려 했다.",
            "신해혁명 이후 위안스카이가 민주 공화정을 지켜내며 중국의 군벌 혼란을 종식시켰다.",
        ],
        "answer_index": 0,
        "rationale": "의화단 운동 진압 후 체결된 신축조약으로 청의 반식민지화가 심화되었고, 이후 쑨원의 혁명 운동과 우창 봉기로 신해혁명이 일어나 아시아 최초의 공화국인 중화민국이 탄생했습니다.",
    },
    {
        "topic": "일본의 개항과 메이지 유신",
        "question": "일본의 개항 이후 추진된 메이지 유신의 개혁 내용으로 옳지 않은 것은?",
        "options": [
            "사무라이 계급의 봉록과 칼 차는 특권을 법으로 강화하여 신분 질서를 유지했다.",
            "폐번치현을 단행하여 지방 세력을 약화하고 천황 중심의 중앙 집권 체제를 확립했다.",
            "징병제를 실시하고 근대적 의무 교육 제도와 지세 개정을 시행했다.",
            "이와쿠라 사절단을 파견하고 대일본 제국 헌법을 제정하여 입헌 군주제의 외형을 갖추었다.",
        ],
        "answer_index": 0,
        "rationale": "메이지 정부는 사민평등을 내세워 신분제를 폐지하고 사무라이의 특권을 축소했으며, 부국강병과 식산흥업 정책으로 근대화를 추진했습니다.",
    },
    {
        "topic": "일본의 제국주의 팽창",
        "question": "메이지 유신 이후 일본이 대외 침략을 본격화하며 벌인 사건과 조약으로 옳은 것은?",
        "options": [
            "청일 전쟁에서 승리해 시모노세키 조약으로 타이완을 차지했고, 러일 전쟁 승리 후 한국을 강점했다.",
            "청일 전쟁에서 패배하여 류큐(오키나와)를 청나라에 반환하고 배상금을 지불했다.",
            "러일 전쟁에서 패배해 남만주 철도 이권과 사할린 남부를 러시아에 넘겨주었다.",
            "정한론을 둘러싼 논쟁 이후 해외 침략을 영구히 포기하고 평화 외교만을 추구했다.",
        ],
        "answer_index": 0,
        "rationale": "일본은 군국주의적 침략 노선을 걸어 청일 전쟁과 러일 전쟁에서 승리하며 동아시아의 제국주의 열강으로 부상했습니다.",
    },
    {
        "topic": "인도의 세포이 항쟁과 영국령 인도 제국",
        "question": "1857년 인도에서 발생한 세포이 항쟁의 원인과 결과로 가장 알맞은 것은?",
        "options": [
            "영국 동인도 회사의 수탈과 종교적 모독이 원인이 되었으며, 진압 후 영국이 인도를 직접 통치하게 되었다.",
            "세포이 항쟁의 승리로 무굴 제국이 부활하고 영국 동인도 회사가 인도에서 완전히 철수했다.",
            "영국 국왕 빅토리아 여왕이 인도 황제 칭호를 포기하고 인도에 완전한 독립을 부여했다.",
            "인도 국민 회의가 주도하여 비폭력·불복종 운동만으로 영국 총독부를 몰아냈다.",
        ],
        "answer_index": 0,
        "rationale": "소와 돼지 기름을 바른 탄약통 사건을 계기로 폭발한 세포이 항쟁은 영국군에 진압되었고, 이후 무굴 제국이 멸망하며 영국 국왕이 인도 황제를 겸하는 직접 지배 체제가 시작되었습니다.",
    },
    {
        "topic": "인도 국민 회의와 민족 운동",
        "question": "19세기 말~20세기 초 인도의 민족 운동에 대한 설명으로 옳은 것은?",
        "options": [
            "영국이 벵골 분할령을 발표하자 스와데시(국산품 애용)와 영국 상품 배척 운동이 거세게 일어났다.",
            "인도 국민 회의는 창립 직후부터 영국의 식민 지배를 찬양하며 독립 운동을 탄압했다.",
            "틸라크 등은 온건한 청원 운동만을 고수하며 스와라지(자치) 요구를 반대했다.",
            "영국은 벵골 분할령을 끝까지 고수하여 콜카타 대회 이후에도 벵골 지역을 영구 분리했다.",
        ],
        "answer_index": 0,
        "rationale": "영국이 힌두교도와 이슬람교도를 이간질하려 벵골 분할령을 내리자 인도 국민 회의는 콜카타 대회에서 스와라지·스와데시·영국 상품 배척·국민 교육을 결의하며 저항했습니다.",
    },
    {
        "topic": "서아시아의 근대화 운동",
        "question": "19세기 서아시아와 이슬람 세계에서 전개된 개혁 운동으로 바르게 연결된 것은?",
        "options": [
            "오스만 제국 - 탄지마트(은혜 개혁)와 청년 튀르크당의 헌법 부활 운동이 전개되었다.",
            "이집트 - 무함마드 알리가 서양 기술 도입을 거부하고 오스만 제국에 완전히 복속되었다.",
            "아라비아반도 - 와하브 운동은 서양식 의회 제도와 세속주의 헌법 제정을 목표로 일어났다.",
            "오스만 제국 - 미드하트 파샤의 헌법 제정 이후 의회가 영구히 유지되며 전제 정치가 사라졌다.",
        ],
        "answer_index": 0,
        "rationale": "오스만 제국은 위기를 극복하기 위해 탄지마트와 미드하트 헌법 제정을 시도했고, 이후 청년 튀르크당이 입헌 정치를 부활시키며 개혁을 추진했습니다.",
    },
    {
        "topic": "제1차 세계대전의 배경과 발발",
        "question": "제1차 세계대전의 발발 배경과 직접적 계기에 대한 설명으로 가장 알맞은 것은?",
        "options": [
            "삼국 동맹과 삼국 협상이 대립하던 중 사라예보 사건이 일어나면서 전쟁이 발발했다.",
            "독일이 범슬라브주의를 내세워 세르비아를 지원하면서 오스트리아와 충돌했다.",
            "러시아가 범게르만주의를 주창하며 발칸반도의 오스트리아 영토를 먼저 침공했다.",
            "미국이 유럽의 식민지 쟁탈전에 개입해 독일에 선전 포고하면서 전쟁이 시작되었다.",
        ],
        "answer_index": 0,
        "rationale": "'유럽의 화약고'라 불리던 발칸반도에서 오스트리아 황태자 부부가 암살된 사라예보 사건을 계기로 동맹과 협상 진영 간의 세계대전이 터졌습니다.",
    },
    {
        "topic": "제1차 세계대전의 전개 양상",
        "question": "제1차 세계대전의 전개 과정에 대한 설명으로 옳은 것은?",
        "options": [
            "독일의 무제한 잠수함 작전을 계기로 미국이 연합국 측에 참전하면서 전세가 기울었다.",
            "기관총·독가스·탱크 같은 신무기가 사용되지 않아 기병 중심의 단기전으로 끝났다.",
            "러시아는 전쟁 끝까지 동부 전선에서 승리하여 독일 베를린을 단독으로 점령했다.",
            "후방의 여성과 민간인은 전쟁 물자 생산에서 완전히 배제되어 사회 참여가 줄었다.",
        ],
        "answer_index": 0,
        "rationale": "서부 전선의 지루한 참호전 속 독일의 무제한 잠수함 작전으로 미국이 참전하고, 내부 혁명으로 독일이 항복하면서 연합국의 승리로 끝났습니다.",
    },
    {
        "topic": "러시아 혁명과 소련의 수립",
        "question": "1917년 러시아 혁명과 이후 사회주의 체제 수립 과정으로 알맞은 것은?",
        "options": [
            "3월 혁명으로 전제정이 무너졌고, 레닌이 이끈 11월 혁명으로 소비에트 정부가 수립되었다.",
            "레닌은 독일과의 전쟁을 끝까지 계속하며 자본가 중심의 임시 정부를 지지했다.",
            "스탈린은 신경제 정책(NEP)을 확대하여 사유 재산과 자유 시장을 전면 복원했다.",
            "제정 러시아가 제1차 세계대전에서 승리하면서 로마노프 왕조가 더욱 강화되었다.",
        ],
        "answer_index": 0,
        "rationale": "전쟁의 고통 속 3월 혁명으로 차르가 퇴위했고, '평화·빵·토지'를 내세운 볼셰비키가 11월 혁명으로 정권을 장악한 뒤 소비에트 사회주의 공화국 연방(소련)을 수립했습니다.",
    },
    {
        "topic": "베르사유 체제와 국제 연맹",
        "question": "제1차 세계대전 이후 성립한 베르사유 체제와 국제 연맹의 한계로 가장 알맞은 것은?",
        "options": [
            "승전국 중심의 보복적 질서였으며, 국제 연맹은 미국·소련 불참과 군사적 제재 수단 부재로 한계를 보였다.",
            "윌슨의 민족 자결주의가 패전국뿐만 아니라 승전국의 모든 식민지에도 공평하게 적용되었다.",
            "독일은 배상금을 전혀 물지 않았고 알자스·로렌 지방을 영구히 보유하게 되었다.",
            "국제 연맹은 상설 국제 평화유지군을 보유하여 1930년대 일본과 독일의 침략을 무력으로 저지했다.",
        ],
        "answer_index": 0,
        "rationale": "베르사유 조약은 독일에 가혹한 배상금과 영토 상실을 강요했고, 국제 연맹은 주요 강대국 불참과 실질적 제재 수단 부족으로 평화 유지에 실패했습니다.",
    },
    {
        "topic": "전간기 아시아의 민족 운동",
        "question": "제1차 세계대전 이후 아시아 각국에서 일어난 민족 운동으로 바르게 연결된 것은?",
        "options": [
            "인도 - 간디가 소금 행진 등 비폭력·불복종 운동을 이끌며 영국 식민 지배에 저항했다.",
            "중국 - 5·4 운동은 파리 강화 회의에서 중국의 모든 요구가 수용된 것을 축하하며 일어났다.",
            "튀르키예 - 무스타파 케말이 술탄제를 부활시키고 이슬람 율법에 따른 신정 정치를 강화했다.",
            "베트남 - 호찌민이 프랑스의 식민 지배를 지지하며 독립 운동 단체를 해산시켰다.",
        ],
        "answer_index": 0,
        "rationale": "전후 민족 자결주의의 영향 속 중국의 5·4 운동, 인도의 간디가 이끈 비폭력·불복종 운동, 튀르키예의 케말 개혁 등 민족 운동이 활발히 전개되었습니다.",
    },
    {
        "topic": "1929년 대공황과 각국의 대응",
        "question": "1929년 미국에서 시작된 세계 대공황과 각국의 극복 방안에 대한 설명으로 옳은 것은?",
        "options": [
            "미국은 뉴딜 정책을 추진했고, 영국과 프랑스는 식민지를 묶는 블록 경제를 형성했다.",
            "루스벨트 대통령은 자유방임주의를 고수하며 정부의 시장 개입과 공공사업을 전면 중단했다.",
            "소련은 자본주의 시장 경제의 타격으로 제1차 5개년 계획을 포기하고 경제 파탄을 맞았다.",
            "독일·이탈리아·일본은 군비를 축소하고 자유 무역을 확대하여 평화적으로 공황을 극복했다.",
        ],
        "answer_index": 0,
        "rationale": "과잉 생산과 주가 폭락으로 시작된 대공황에 맞서 미국은 국가 개입과 공공사업 중심의 뉴딜 정책을, 영·프는 블록 경제를, 전체주의 국가는 대외 침략을 택했습니다.",
    },
    {
        "topic": "전체주의의 등장과 침략",
        "question": "1920~1930년대 이탈리아·독일·일본에서 등장한 전체주의에 대한 설명으로 알맞은 것은?",
        "options": [
            "개인의 자유보다 국가와 민족을 우선시하며 일당 독재와 군국주의적 대외 팽창을 추구했다.",
            "무솔리니의 파시스트당과 히틀러의 나치당은 의회 민주주의와 소수 민족 보호를 최우선 가치로 삼았다.",
            "일본은 만주 사변과 중일 전쟁을 일으킨 뒤 국제 연맹의 권고를 받아들여 만주에서 철수했다.",
            "히틀러는 베르사유 조약을 준수하기 위해 라인란트 비무장 지대를 유지하고 재군비를 금지했다.",
        ],
        "answer_index": 0,
        "rationale": "이탈리아의 파시즘, 독일의 나치즘, 일본의 군국주의는 대공황의 혼란 속에서 대중의 지지를 얻어 독재 체제를 구축하고 침략 전쟁을 일으켰습니다.",
    },
    {
        "topic": "제2차 세계대전의 발발과 전개",
        "question": "제2차 세계대전의 주요 전개 과정을 바르게 설명한 것은?",
        "options": [
            "독일의 폴란드 침공으로 시작되었으며, 독소 불가침 조약을 깬 독일의 소련 침공과 일본의 진주만 기습으로 확대되었다.",
            "영국과 프랑스가 뮌헨 회담에서 독일의 체코슬로바키아 병합을 무력으로 저지하면서 전쟁이 시작되었다.",
            "스탈린그라드 전투에서 독일이 승리하면서 소련이 항복하고 동부 전선이 완전히 종결되었다.",
            "미국은 전쟁 끝까지 중립을 지켜 태평양 전쟁이나 노르망디 상륙 작전에 전혀 참여하지 않았다.",
        ],
        "answer_index": 0,
        "rationale": "1939년 독일의 폴란드 침공으로 시작된 전쟁은 독일의 소련 침공과 1941년 일본의 진주만 기습을 거치며 전 세계적 규모의 대전으로 확대되었습니다.",
    },
    {
        "topic": "연합국의 반격과 전쟁의 종결",
        "question": "제2차 세계대전 후반 연합국의 반격과 추축국의 항복 과정으로 옳은 것은?",
        "options": [
            "미드웨이 해전과 스탈린그라드 전투, 노르망디 상륙 작전을 거치며 이탈리아·독일·일본이 차례로 항복했다.",
            "일본이 미드웨이 해전에서 승리한 뒤 미국 본토를 점령하며 태평양 전쟁의 주도권을 잡았다.",
            "독일은 노르망디 상륙 작전을 격퇴하고 원자 폭탄을 개발해 연합국으로부터 항복을 받아냈다.",
            "일본은 포츠담 선언을 즉시 수락하여 히로시마와 나가사키에 원자 폭탄이 투하되지 않았다.",
        ],
        "answer_index": 0,
        "rationale": "연합국은 미드웨이 해전, 스탈린그라드 전투, 노르망디 상륙 작전으로 전세를 역전시켰고, 소련의 대일전 참전과 원자 폭탄 투하 이후 일본이 항복하며 종전되었습니다.",
    },
    {
        "topic": "전시 인권 침해와 전후 처리",
        "question": "제2차 세계대전 중 자행된 반인륜적 범죄와 전후 처리에 대한 설명으로 가장 알맞은 것은?",
        "options": [
            "나치의 홀로코스트와 일본의 일본군 '위안부' 강제 동원·생체 실험이 자행되었고, 전후 뉘른베르크·도쿄 재판이 열렸다.",
            "전쟁 기간 중 제네바 협약이 철저히 준수되어 포로 학대나 민간인 학살이 전혀 발생하지 않았다.",
            "뉘른베르크 국제 군사 재판에서는 독일 전범들이 모두 무죄 판결을 받고 석방되었다.",
            "국제 연합(UN)은 제2차 세계대전이 발발하기 직전인 1938년에 창설되어 전쟁을 예방했다.",
        ],
        "answer_index": 0,
        "rationale": "제2차 세계대전 중 유대인 대학살(홀로코스트)과 일본군의 반인륜적 전쟁 범죄가 일어났으며, 종전 후 국제 군사 재판과 함께 평화 유지를 위한 국제 연합(UN)이 출범했습니다.",
    },
    {
        "topic": "제2차 세계대전 중 주요 국제 회담",
        "question": "제2차 세계대전 중 연합국 지도자들이 전후 처리와 한국의 독립 등을 논의한 회담의 연결로 옳은 것은?",
        "options": [
            "카이로 회담 - 한국을 '적절한 시기에 독립시킨다'는 내용이 최초로 국제적으로 합의되었다.",
            "얄타 회담 - 독일의 분할 점령을 포기하고 소련의 대일전 참전을 공식적으로 금지했다.",
            "포츠담 회담 - 일본의 조건부 항복을 허용하고 천황제와 군국주의 체제를 그대로 유지하기로 했다.",
            "대서양 헌장 - 추축국 지도자들이 모여 영토 확장과 식민지 재분할 원칙을 선언했다.",
        ],
        "answer_index": 0,
        "rationale": "1943년 미·영·중 정상이 모인 카이로 회담에서 처음으로 한국의 독립이 약속되었고, 이후 얄타 회담과 포츠담 회담을 통해 전후 질서가 구체화되었습니다.",
    },
    {
        "topic": "냉전 체제의 형성",
        "question": "제2차 세계대전 이후 형성된 냉전 체제의 전개 과정으로 가장 알맞은 것은?",
        "options": [
            "트루먼 독트린과 마셜 계획에 맞서 소련이 코민포름과 코메콘을 결성하며 양극 체제가 고착화되었다.",
            "미국과 소련이 북대서양 조약 기구(NATO)에 함께 가입하여 군사 동맹을 맺었다.",
            "베를린 봉쇄 이후 독일이 평화적으로 즉시 통일되면서 유럽의 이념 대립이 사라졌다.",
            "쿠바 미사일 위기에서 소련이 미국 본토에 핵미사일을 발사하면서 제3차 세계대전이 발발했다.",
        ],
        "answer_index": 0,
        "rationale": "미국 중심의 자본주의 진영(트루먼 독트린·마셜 계획·NATO)과 소련 중심의 사회주의 진영(코민포름·코메콘·바르샤바 조약 기구)이 대립하는 냉전 체제가 형성되었습니다.",
    },
    {
        "topic": "제3세계의 등장과 비동맹 회의",
        "question": "냉전 체제 속에서 아시아·아프리카 신생 독립국들이 주도한 움직임으로 옳은 것은?",
        "options": [
            "반둥 회의에서 평화 10원칙을 채택하며 미·소 어느 진영에도 속하지 않는 제3세계를 형성했다.",
            "반둥 회의에서 서구 제국주의 열강의 식민 지배 복귀를 환영하는 공동 성명을 발표했다.",
            "신생 독립국들은 모두 바르샤바 조약 기구에 가입하여 소련의 군사적 지휘를 받았다.",
            "비동맹 운동은 인종 차별을 옹호하고 핵무기 개발 경쟁을 적극 장려하는 방향으로 전개되었다.",
        ],
        "answer_index": 0,
        "rationale": "1955년 인도네시아 반둥에서 열린 아시아·아프리카 회의에서 반식민주의와 평화 공존을 내세운 평화 10원칙이 채택되며 제3세계의 연대가 강화되었습니다.",
    },
    {
        "topic": "동아시아의 전후 변화와 중국",
        "question": "제2차 세계대전 이후 동아시아 정세의 변화에 대한 설명으로 가장 알맞은 것은?",
        "options": [
            "중국에서는 국공 내전 끝에 마오쩌둥이 중화인민공화국을 수립했고, 장제스의 국민당 정부는 타이완으로 이동했다.",
            "일본은 샌프란시스코 강화 조약 체결 이후에도 1970년대까지 연합국 최고 사령부의 직접 통치를 받았다.",
            "6·25 전쟁의 발발로 미국의 대일 정책이 약화되면서 일본 경제가 장기간 붕괴 상태에 빠졌다.",
            "한국은 1945년 광복 직후 단일 통일 정부를 수립하여 남북 분단을 겪지 않았다.",
        ],
        "answer_index": 0,
        "rationale": "종전 후 중국은 국공 내전을 거쳐 1949년 중화인민공화국이 수립되었고, 냉전 격화와 6·25 전쟁 특수를 배경으로 일본은 미국의 지원 속 주권을 회복하며 경제 부흥을 이루었습니다.",
    },
    {
        "topic": "명~제2차 세계대전 핵심 흐름 종합",
        "question": "명나라 성립부터 제2차 세계대전 종전까지의 세계사적 흐름을 바르게 파악한 것은?",
        "options": [
            "은 중심의 세계 교역망 형성 -> 시민 혁명과 산업 혁명 -> 제국주의 팽창 -> 두 차례의 세계대전과 식민지 해방",
            "산업 혁명의 발생 -> 신항로 개척과 은 유입 -> 명나라의 건국 -> 절대 왕정의 성립과 계몽사상",
            "제1차 세계대전 발발 -> 영국 명예혁명 -> 아편 전쟁과 난징 조약 -> 프랑스 인권 선언 발표",
            "냉전 체제의 성립 -> 메이지 유신과 신해혁명 -> 오스만 제국의 콘스탄티노폴리스 점령 -> 대공황 발생",
        ],
        "answer_index": 0,
        "rationale": "근세의 교역망 확대(명·청, 신항로 개척)에서 근대의 시민·산업 혁명과 제국주의 침략을 거쳐, 두 차례 세계대전 이후 식민지 독립과 냉전 질서로 이어지는 흐름입니다.",
    },
]

OPTION_LABELS = ["1", "2", "3", "4"]
DEVICE_OPTIONS = ["PC", "태블릿", "휴대폰", "노트북"]


def get_middle_school_grade(percent_score: int) -> dict[str, str]:
    """백분위 점수에 따라 중학교 2학년 성취도(A~E)를 반환합니다."""
    if percent_score >= 90:
        return {
            "grade": "A",
            "title": "중2 성취도 A등급 (90% 이상)",
            "desc": "최상위권 성취 수준입니다. 명나라부터 제2차 세계대전까지의 핵심 흐름을 훌륭하게 이해하고 있습니다.",
        }
    if percent_score >= 80:
        return {
            "grade": "B",
            "title": "중2 성취도 B등급 (80~89%)",
            "desc": "우수 성취 수준입니다. 틀린 문항만 한 번 더 점검하면 A등급도 충분히 가능합니다.",
        }
    if percent_score >= 70:
        return {
            "grade": "C",
            "title": "중2 성취도 C등급 (70~79%)",
            "desc": "보통 성취 수준입니다. 오답 다시 풀기로 개념을 한 번 더 정리해 보세요.",
        }
    if percent_score >= 60:
        return {
            "grade": "D",
            "title": "중2 성취도 D등급 (60~69%)",
            "desc": "기초 성취 수준입니다. 단원별 핵심 키워드와 오답 해설을 꼼꼼히 복습해 보세요.",
        }
    return {
        "grade": "E",
        "title": "중2 성취도 E등급 (60% 미만)",
        "desc": "기본 개념 복습이 필요한 단계입니다. 오답만 다시 풀기를 활용해 문항을 차근차근 익혀 보세요.",
    }


def init_quiz_state(import random


def _shuffle_question_options(question_item: dict[str, Any]) -> dict[str, Any]:
    """문항의 보기 순서를 무작위로 섞고 섞인 위치에 맞게 answer_index를 갱신합니다."""
    indexed_options = list(enumerate(question_item["options"]))
    random.shuffle(indexed_options)

    new_options = [opt_text for _, opt_text in indexed_options]
    new_answer_index = next(
        new_idx
        for new_idx, (old_idx, _) in enumerate(indexed_options)
        if old_idx == question_item["answer_index"]
    )

    shuffled = dict(question_item)
    shuffled["options"] = new_options
    shuffled["answer_index"] = new_answer_index
    return shuffled


def init_quiz_state(wrong_items: list[dict[str, Any]] | None = None, is_retry: bool = False) -> None:
    """퀴즈 진행 상태를 초기화합니다."""
    if is_retry and wrong_items:
        base_questions = [
            {
                "topic": item["topic"],
                "question": item["question"],
                "options": item["options"],
                "answer_index": item["answer_index"],
                "rationale": item["rationale"],
                "original_number": item["original_number"],
            }
            for item in wrong_items
        ]
        st.session_state.is_wrong_retry_mode = True
    else:
        base_questions = [
            {**q, "original_number": idx + 1} for idx, q in enumerate(QUIZ_DATA)
        ]
        st.session_state.is_wrong_retry_mode = False

    st.session_state.active_questions = [
        _shuffle_question_options(q) for q in base_questions
    ]
    st.session_state.current_index = 0
    st.session_state.correct_count = 0
    st.session_state.selected_option = None
    st.session_state.is_submitted = False
    st.session_state.wrong_questions = []
    st.session_state.finished = False) -> None:
    """퀴즈 진행 상태를 초기화합니다."""
    if is_retry and wrong_items:
        st.session_state.active_questions = [
            {
                "topic": item["topic"],
                "question": item["question"],
                "options": item["options"],
                "answer_index": item["answer_index"],
                "rationale": item["rationale"],
                "original_number": item["original_number"],
            }
            for item in wrong_items
        ]
        st.session_state.is_wrong_retry_mode = True
    else:
        st.session_state.active_questions = [
            {**q, "original_number": idx + 1} for idx, q in enumerate(QUIZ_DATA)
        ]
        st.session_state.is_wrong_retry_mode = False

    st.session_state.current_index = 0
    st.session_state.correct_count = 0
    st.session_state.selected_option = None
    st.session_state.is_submitted = False
    st.session_state.wrong_questions = []
    st.session_state.finished = False


def send_support_to_formspree(payload: dict[str, Any]) -> tuple[bool, str]:
    """Formspree 엔드포인트로 JSON 데이터를 전송합니다."""
    if not FORMSPREE_ENDPOINT.strip():
        return False, f"전송 주소가 설정되지 않았습니다. 수신 대상: {TARGET_EMAIL}"

    try:
        request_data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            FORMSPREE_ENDPOINT.strip(),
            data=request_data,
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json",
                "User-Agent": "Mozilla/5.0",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            if 200 <= resp.status < 300:
                return True, "제출이 완료되었습니다. 소중한 의견 감사합니다!"
            return False, f"서버 응답 코드({resp.status})로 인해 전송에 실패했습니다."
    except urllib.error.HTTPError as http_err:
        return False, f"전송 중 HTTP 오류({http_err.code})가 발생했습니다."
    except urllib.error.URLError as url_err:
        return False, f"네트워크 연결 오류로 전송하지 못했습니다: {url_err.reason}"
    except Exception as exc:
        return False, f"전송 중 예기치 않은 오류가 발생했습니다: {exc}"


def ensure_session_defaults() -> None:
    """세션 상태 기본값을 보장합니다."""
    if "active_questions" not in st.session_state:
        init_quiz_state(is_retry=False)
    if "support_open" not in st.session_state:
        st.session_state.support_open = False
    if "inq_consent_detail_open" not in st.session_state:
        st.session_state.inq_consent_detail_open = False
    if "bug_consent_detail_open" not in st.session_state:
        st.session_state.bug_consent_detail_open = False
    if "support_status" not in st.session_state:
        st.session_state.support_status = None


def render_quiz_section() -> None:
    """퀴즈 문항 풀이와 결과 화면을 렌더링합니다."""
    questions = st.session_state.active_questions
    total = len(questions)
    is_retry = st.session_state.is_wrong_retry_mode
    points_per_question = 100 // max(total, 1)

    # 상단 점수 및 진행률 요약
    top_col1, top_col2 = st.columns([1.3, 1.7])
    with top_col1:
        if st.session_state.finished:
            progress_val = 1.0
            st.caption(f"완료 ({total} / {total} 문항)")
        else:
            progress_val = st.session_state.current_index / max(total, 1)
            current_q = questions[st.session_state.current_index]
            if is_retry:
                st.caption(
                    f"오답 복습 {st.session_state.current_index + 1} / {total} (원래 {current_q['original_number']}번)"
                )
            else:
                st.caption(f"문항 {st.session_state.current_index + 1} / {total}")
        st.progress(progress_val)

    with top_col2:
        if is_retry:
            st.metric("오답 복습 정답", f"{st.session_state.correct_count} / {total}문항")
        else:
            pct_now = round((st.session_state.correct_count / max(total, 1)) * 100)
            score_text = f"{st.session_state.correct_count * points_per_question} / 100점 ({pct_now}%)"
            st.markdown(
                f"""
                <div style="line-height: 1.3;">
                    <div style="font-size: 0.875rem; color: #9ca3af; margin-bottom: 0.25rem;">현재 점수</div>
                    <div style="font-size: 1.6rem; font-weight: 700; white-space: nowrap;">{score_text}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.divider()

    # 최종 결과 화면
    if st.session_state.finished:
        percent_score = round((st.session_state.correct_count / max(total, 1)) * 100)
        raw_score = st.session_state.correct_count * 2
        grade_info = get_middle_school_grade(percent_score)

        st.subheader("퀴즈 완료!")
        m1, m2, m3 = st.columns(3)
        with m1:
            if is_retry:
                st.metric("오답 복습 정답률", f"{percent_score}%")
            else:
                st.metric("최종 점수", f"{raw_score}점 / 100점")
        with m2:
            st.metric("백분위 점수", f"{percent_score}%")
        with m3:
            st.metric("중학교 2학년 성취도", f"{grade_info['grade']}등급")

        st.info(f"**{grade_info['title']}** - {grade_info['desc']}")
        st.caption(f"총 {total}문항 중 {st.session_state.correct_count}문항을 맞혔습니다.")

        # 중학교 2학년 성취평가 기준표
        with st.expander("중학교 2학년 성취평가 기준 (A ~ E) 보기", expanded=True):
            c1, c2, c3, c4, c5 = st.columns(5)
            c1.success("**A등급**\n\n90% 이상")
            c2.info("**B등급**\n\n80% ~ 89%")
            c3.info("**C등급**\n\n70% ~ 79%")
            c4.warning("**D등급**\n\n60% ~ 69%")
            c5.error("**E등급**\n\n60% 미만")

        # 오답 다시 보기
        st.subheader("오답 다시 보기")
        wrong_list = st.session_state.wrong_questions
        if not wrong_list:
            st.success("틀린 문항이 없습니다! 모든 문항을 완벽하게 맞혔습니다.")
        else:
            for item in wrong_list:
                with st.container(border=True):
                    st.markdown(f"**{item['number']}번 · {item['topic']}**")
                    st.markdown(f"**문제:** {item['question']}")
                    st.markdown(f":red[**내 선택:** {item['user_answer']}]")
                    st.markdown(f":green[**정답:** {item['correct_answer']}]")
                    st.caption(f"해설: {item['rationale']}")

        # 다시 풀기 버튼
        btn_col1, btn_col2 = st.columns(2)
        with btn_col1:
            if wrong_list:
                if st.button(
                    f"오답만 다시 풀기 ({len(wrong_list)}문항)",
                    type="primary",
                    use_container_width=True,
                ):
                    init_quiz_state(wrong_items=wrong_list, is_retry=True)
                    st.rerun()
        with btn_col2:
            if st.button("처음부터 전체 다시 풀기", use_container_width=True):
                init_quiz_state(is_retry=False)
                st.rerun()
        return

    # 현재 문항 풀이 화면
    item = questions[st.session_state.current_index]
    topic_label = (
        f"오답 복습 · 기존 {item['original_number']}번 · {item['topic']}"
        if is_retry
        else f"{item['original_number']}번 · {item['topic']}"
    )
    st.caption(topic_label)
    st.markdown(f"### {item['question']}")

    # 네모 칸 버튼형 선택지 (4개)
    for idx, opt_text in enumerate(item["options"]):
        label_prefix = f"[{OPTION_LABELS[idx]}] "
        if not st.session_state.is_submitted:
            clicked = st.button(
                f"{label_prefix}{opt_text}",
                key=f"opt_{st.session_state.current_index}_{idx}",
                use_container_width=True,
            )
            if clicked:
                st.session_state.selected_option = idx
                st.session_state.is_submitted = True
                if idx == item["answer_index"]:
                    st.session_state.correct_count += 1
                else:
                    st.session_state.wrong_questions.append(
                        {
                            "topic": item["topic"],
                            "question": item["question"],
                            "options": item["options"],
                            "answer_index": item["answer_index"],
                            "rationale": item["rationale"],
                            "original_number": item["original_number"],
                            "number": item["original_number"],
                            "user_answer": opt_text,
                            "correct_answer": item["options"][item["answer_index"]],
                        }
                    )
                st.rerun()
        else:
            # 채점 완료 후 선택지 상태 표시
            is_right_choice = idx == item["answer_index"]
            is_user_wrong = (idx == st.session_state.selected_option) and (not is_right_choice)
            if is_right_choice:
                st.success(f"정답 선택지 - {label_prefix}{opt_text}")
            elif is_user_wrong:
                st.error(f"선택한 오답 - {label_prefix}{opt_text}")
            else:
                st.button(
                    f"{label_prefix}{opt_text}",
                    key=f"done_opt_{st.session_state.current_index}_{idx}",
                    disabled=True,
                    use_container_width=True,
                )

    # 해설 및 다음 문항 버튼
    if st.session_state.is_submitted:
        if st.session_state.selected_option == item["answer_index"]:
            msg = "정답입니다! 오답을 해결했어요." if is_retry else "정답입니다! (+2점)"
            st.success(f"**{msg}**\n\n해설: {item['rationale']}")
        else:
            ans_num = OPTION_LABELS[item["answer_index"]]
            st.error(f"**아쉽습니다! 정답은 {ans_num}번입니다.**\n\n해설: {item['rationale']}")

        is_last = st.session_state.current_index == total - 1
        next_label = "결과 확인하기 ->" if is_last else "다음 문항 ->"
        if st.button(next_label, type="primary", use_container_width=True):
            if is_last:
                st.session_state.finished = True
            else:
                st.session_state.current_index += 1
                st.session_state.selected_option = None
                st.session_state.is_submitted = False
            st.rerun()


def render_footer_and_support() -> None:
    """하단 서명(-by 김이강-)과 눌러서 여는 문의/오류 제보 폼을 렌더링합니다."""
    st.divider()
    st.markdown(
        "<p style='text-align: center; font-weight: 700; font-size: 1.05rem; margin-bottom: 0.75rem;'>-by 김이강-</p>",
        unsafe_allow_html=True,
    )

    _, center_col, _ = st.columns([1, 2, 1])
    with center_col:
        toggle_label = (
            "문의 및 오류 제보 닫기" if st.session_state.support_open else "문의 및 오류 제보 열기"
        )
        if st.button(toggle_label, key="toggle_support_btn", use_container_width=True):
            st.session_state.support_open = not st.session_state.support_open
            st.rerun()

    if not st.session_state.support_open:
        return

    with st.container(border=True):
        st.subheader("문의 및 오류 제보")
        st.caption("작성 후 제출 버튼을 누르면 입력한 내용이 전송됩니다.")

        if st.session_state.support_status:
            status_type, status_msg = st.session_state.support_status
            if status_type == "success":
                st.success(status_msg)
            else:
                st.error(status_msg)

        tab_inquiry, tab_bug = st.tabs(["문의하기", "오류 제보"])

        # 1. 문의하기 양식
        with tab_inquiry:
            with st.form("inquiry_form", clear_on_submit=True):
                c1, c2 = st.columns(2)
                inq_name = c1.text_input("이름 *", placeholder="홍길동")
                inq_phone = c2.text_input("전화번호 *", placeholder="010-1234-5678")
                inq_title = st.text_input("제목 *", placeholder="문의 제목을 입력하세요")
                inq_desc = st.text_area("설명 *", placeholder="문의 내용을 자세히 적어주세요", height=120)

                st.markdown("**[필수] 개인정보 수집 및 이용 동의**")
                inq_consent = st.checkbox(
                    "문의 답변 처리를 위해 전화번호 수집 및 개인정보 수집에 동의합니다.",
                    key="inq_consent_checkbox",
                )
                inq_submitted = st.form_submit_button("문의 보내기", type="primary", use_container_width=True)

            if st.button(
                "전화번호 수집 및 개인정보 수집 설명 보기/닫기",
                key="inq_detail_toggle_btn",
            ):
                st.session_state.inq_consent_detail_open = not st.session_state.inq_consent_detail_open
                st.rerun()

            if st.session_state.inq_consent_detail_open:
                st.info(
                    "**전화번호 수집 및 개인정보 수집 안내**\n"
                    "- 수집 항목: 이름, 전화번호, 문의 제목 및 설명 내용\n"
                    "- 이용 목적: 문의 내용 확인, 답변 안내 및 이용자 응대\n"
                    "- 보유 및 이용 기간: 문의 처리 완료 후 관련 법령 및 내부 기준에 따라 보관 후 파기하며, "
                    "동의 거부 시 문의 접수가 제한됩니다."
                )

            if inq_submitted:
                if not inq_name.strip() or not inq_phone.strip() or not inq_title.strip() or not inq_desc.strip():
                    st.session_state.support_status = ("error", "이름, 전화번호, 제목, 설명을 모두 입력해 주세요.")
                elif not inq_consent:
                    st.session_state.support_status = (
                        "error",
                        "[필수] 전화번호 수집 및 개인정보 수집에 동의해 주세요.",
                    )
                else:
                    subject = f"[역사 퀴즈 문의] {inq_title.strip()}"
                    payload = {
                        "formType": "문의하기",
                        "name": inq_name.strip(),
                        "phone": inq_phone.strip(),
                        "title": inq_title.strip(),
                        "description": inq_desc.strip(),
                        "privacyConsent": "전화번호 수집 및 개인정보 수집 동의 완료",
                        "_subject": subject,
                    }
                    ok, msg = send_support_to_formspree(payload)
                    st.session_state.support_status = ("success" if ok else "error", msg)
                st.rerun()

        # 2. 오류 제보 양식
        with tab_bug:
            with st.form("bug_form", clear_on_submit=True):
                bug_device = st.radio(
                    "이용 디바이스 *",
                    options=DEVICE_OPTIONS,
                    horizontal=True,
                )
                c1, c2 = st.columns(2)
                bug_name = c1.text_input("이름 *", placeholder="홍길동", key="bug_name_input")
                bug_phone = c2.text_input("전화번호 *", placeholder="010-1234-5678", key="bug_phone_input")
                bug_title = st.text_input("제목 *", placeholder="예: 12번 문항 선택지 오류 제보", key="bug_title_input")
                bug_desc = st.text_area(
                    "설명 *",
                    placeholder="발생한 오류 상황과 화면 상태를 자세히 적어주세요",
                    height=120,
                    key="bug_desc_input",
                )

                st.markdown("**[필수] 개인정보 및 디바이스 정보 수집 동의**")
                bug_consent = st.checkbox(
                    "오류 확인 및 안내를 위해 전화번호 수집 및 개인정보 수집, 사용자 디바이스 정보 수집에 동의합니다.",
                    key="bug_consent_checkbox",
                )
                bug_submitted = st.form_submit_button("오류 제보 보내기", type="primary", use_container_width=True)

            if st.button(
                "전화번호 수집 및 개인정보 수집, 사용자 디바이스 정보 수집 설명 보기/닫기",
                key="bug_detail_toggle_btn",
            ):
                st.session_state.bug_consent_detail_open = not st.session_state.bug_consent_detail_open
                st.rerun()

            if st.session_state.bug_consent_detail_open:
                st.info(
                    "**전화번호 수집 및 개인정보 수집, 사용자 디바이스 정보 수집 안내**\n"
                    "- 수집 항목: 이름, 전화번호, 이용 디바이스(PC, 태블릿, 휴대폰, 노트북), 오류 제목 및 설명 내용\n"
                    "- 이용 목적: 제보된 오류 재현 및 원인 파악, 수정 진행 상황 안내\n"
                    "- 보유 및 이용 기간: 오류 확인 및 조치 완료 후 관련 법령 및 내부 기준에 따라 보관 후 파기하며, "
                    "동의 거부 시 오류 제보 접수가 제한됩니다."
                )

            if bug_submitted:
                if not bug_name.strip() or not bug_phone.strip() or not bug_title.strip() or not bug_desc.strip():
                    st.session_state.support_status = ("error", "이름, 전화번호, 제목, 설명을 모두 입력해 주세요.")
                elif not bug_consent:
                    st.session_state.support_status = (
                        "error",
                        "[필수] 전화번호 수집 및 개인정보 수집, 사용자 디바이스 정보 수집에 동의해 주세요.",
                    )
                else:
                    subject = f"[역사 퀴즈 오류 제보 - {bug_device}] {bug_title.strip()}"
                    payload = {
                        "formType": "오류 제보",
                        "device": bug_device,
                        "name": bug_name.strip(),
                        "phone": bug_phone.strip(),
                        "title": bug_title.strip(),
                        "description": bug_desc.strip(),
                        "privacyConsent": "전화번호 수집 및 개인정보 수집, 사용자 디바이스 정보 수집 동의 완료",
                        "_subject": subject,
                    }
                    ok, msg = send_support_to_formspree(payload)
                    st.session_state.support_status = ("success" if ok else "error", msg)
                st.rerun()


def main() -> None:
    """Streamlit 앱 진입점입니다."""
    st.set_page_config(
        page_title="비상 역사 2: 명~2차 세계대전 퀴즈",
        page_icon="📚",
        layout="centered",
    )
    ensure_session_defaults()

    st.caption("중학교 비상 역사 2 (사파비 왕조 제외 - 50문항)")
    st.title("명나라 ~ 제2차 세계대전 핵심 퀴즈")

    render_quiz_section()
    render_footer_and_support()


if __name__ == "__main__":
    main()
