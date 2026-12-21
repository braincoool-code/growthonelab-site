"""중국어 안내 페이지 3개(/zh-cn/, /zh-tw/, /zh-hk/)를 만든다. build_posts.py 가 마지막에 불러 쓴다.

문구 기준: 사업계획서 최종본(2026-12)
- 첫 화면은 '한국 파트너 찾기(매칭)'를 앞세운다. 매칭 플랫폼은 '筹备中/籌備中'(준비 중)으로만 쓰고, 운영 중인 것처럼 쓰지 않는다.
- 매칭 점수 배점과 고객사 이름은 싣지 않는다. 일정은 '2027년 하반기 공개 목표'로만 쓴다.
- 지역 표현: 대륙 简体(对接·数据·搜索), 대만 繁體(媒合·資料·搜尋·LINE), 홍콩·마카오 繁體(配對·數據·搜尋·電郵·韓圜)
- GEO 용어: 生成式引擎优化（GEO） / 生成式引擎優化（GEO）
- 위챗·LINE 아이디를 공개하게 되면 각 지역의 "contact_extra" 에 한 줄로 넣는다(지금은 비어 있음)
"""
import datetime
import html
import json
from string import Template

ORDER = ["zh-cn", "zh-tw", "zh-hk"]
SWITCH = [("zh-cn", "zh-CN", "简体"), ("zh-tw", "zh-TW", "台灣"), ("zh-hk", "zh-HK", "香港")]

L = {}

L["zh-cn"] = dict(
    lang="zh-CN", og_locale="zh_CN",
    font='-apple-system,"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans SC","Source Han Sans SC","Apple SD Gothic Neo","Malgun Gothic",sans-serif',
    title="寻找韩国合作伙伴｜韩中企业B2B对接平台（筹备中）｜GrowthOneLab",
    desc="GrowthOneLab正在筹备以企业数据与AI连接韩国与中国企业的双向B2B对接平台，帮助中国企业寻找可靠的韩国供应商、制造商与合作伙伴。预计2027年下半年上线，现开放预先登记。",
    name="韩中企业B2B对接平台（筹备中）",
    llms_title="중국어(간체·중국 대륙) 안내: 寻找韩国合作伙伴",
    llms_desc="중국 대륙 기업용 한국 파트너 찾기 안내와 사전 등록. 한·중 B2B 매칭 플랫폼은 준비 중",
    nav=["平台", "流程", "关于我们"], nav_label="页面导航", lang_label="语言",
    btn_register="预先登记", btn_how="了解对接方式",
    badge="筹备中",
    h1="寻找可靠的韩国合作伙伴",
    sub="以企业数据与AI连接韩国与中国企业的B2B对接平台正在筹备中。我们将为寻找韩国供应商、制造商和合作伙伴的中国企业，推荐附有依据的候选企业，并协助实地核实，直到签约。",
    launch="平台预计2027年下半年上线。现在预先登记，上线消息将第一时间通知您。",
    why_h="为什么需要这个平台",
    why=[("韩国企业信息不容易找到。", "韩国企业的信息大多以韩文集中在韩国本土门户网站。自2023年5月起，在中国大陆不使用VPN很难访问这些网站（韩国驻华大使馆，2023年8月）。"),
         ("很难确认对方是否可靠。", "据韩国贸易协会（2024年）调查，中华区企业认为最大的困难是缺乏韩国市场信息（48.3%）。韩国供应商的产能与交期，也很难在当地确认。"),
         ("AI回答正成为寻找供应商的新入口。", "中国AI应用月活跃用户已达4.46亿（QuestMobile，2026年3月），2026年7月首个GEO行业标准（T/CGCC 119-2026）开始实施。越来越多采购人员通过AI搜索寻找供应商。")],
    steps_h="三个步骤，连接韩中企业",
    steps=[("GEO诊断", "检查韩国企业在中文AI回答中是否被看见、如何被介绍。", "now", "韩国企业 · 咨询服务"),
           ("GEO准备（AX咨询）", "帮助韩国企业建立能被中华区搜索到的中文官网，进行生成式引擎优化（GEO），并实现询盘回复自动化。", "now", "韩国企业 · 咨询服务"),
           ("韩中企业对接", "以企业数据与AI推荐交易可能性高的对象并附上依据，协助实地核实，直到签约。", "soon", "筹备中 · 可预先登记")],
    steps_note="第①②步帮助韩国企业在中文AI回答中被看见；第③步对接平台正在筹备中。",
    how_h="上线后的对接方式",
    how=["以企业信息、招标与招聘数据整理韩国与中华区企业，只推荐经两个以上来源核实的企业。",
         "从品类匹配度、当前采购需求、企业可信度、AI搜索可见度四个维度判断交易可能性。",
         "每项推荐都附上注明出处的依据，提供中文与韩文版本。",
         "对接后，在同一界面跟进会面、样品、谈判到签约的进度。",
         "由曾管理中国6家法人损益、担任台湾分公司总经理6年的代表与当地顾问，亲自核实对方企业，包括韩国工厂的实地核实。",
         "首个行业为纺织·面料，之后将扩展到材料·零部件·设备。"],
    about_h="关于GrowthOneLab",
    about_p="GrowthOneLab（그로스원랩）是一家位于韩国首尔的咨询公司，为中小企业提供成长咨询、中华区市场进入咨询与AI转型（AX）咨询。",
    founder="代表 Okkyum Lee（이옥겸）", portrait_alt="GrowthOneLab代表 Okkyum Lee",
    facts=["曾在上海常驻4年，统筹管理中国6家法人的损益。",
           "曾任台湾分公司总经理6年，营收由约10亿韩元增长到约200亿韩元。",
           "在SK集团旗下公司负责战略企划与全球B2B营销23年。",
           "台湾国立政治大学MBA、上海交通大学EMBA。"],
    reg_h="预先登记",
    reg_intro="平台上线消息与首批对接安排，将优先通知已登记的企业。只需填写四项。",
    f_company="公司名称", f_industry="行业", f_partner="寻找的合作伙伴", f_contact="联系方式（邮箱、微信或电话）",
    choose="请选择",
    industries=["纺织·面料", "材料·零部件·设备", "食品", "化妆品·日用品", "其他"],
    partners=["韩国供应商·制造商", "韩国经销商·进口商", "进入韩国市场的合作伙伴", "其他"],
    hidden="中国企业 (/zh-cn/)", subject="[平台预先登记] 中国企业 (zh-cn)",
    submit="提交登记", sending="正在提交…", ok_msg="登记成功。平台上线时，我们会第一时间通知您。",
    agree='<label><input type="checkbox" required><span>（必填）同意收集和使用个人信息。</span></label><details><summary>查看详情</summary><ul><li>目的：登记确认联系与平台上线通知</li><li>项目：公司名称、行业、寻找的合作伙伴、联系方式</li><li>保存期限：平台上线通知后1年（申请撤回后立即删除）</li><li>提交内容保存在Google表格（Google LLC，美国）。</li><li>您可以不同意，但将无法完成登记。</li></ul><a href="/privacy/" hreflang="ko" lang="ko">个人信息处理方针（韩文）</a></details>', privacy='个人信息处理方针',
    out_msg="提交没有成功。请复制以下内容发送至 founder@growthonelab.com，或用邮件程序发送。",
    copy="复制内容", copied="已复制", mail_btn="用邮件程序发送",
    faq_h="常见问题",
    faq=[("平台什么时候上线？", "预计2027年下半年上线。确定日期后，将优先通知已预先登记的企业。"),
         ("预先登记后可以马上对接吗？", "还不可以。预先登记是为了优先收到上线消息与首批对接安排。平台目前仍在筹备中。"),
         ("什么是生成式引擎优化（GEO）？", "生成式引擎优化（GEO）是让企业官网与内容在AI搜索、AI助手生成回答时被找到并引用的工作。我们帮助韩国企业在中文AI回答中被看见，让中国采购人员更容易找到可靠的韩国供应商。"),
         ("哪些企业适合登记？", "正在寻找韩国供应商、制造商或合作伙伴的中国企业，以及希望进入韩国市场的中国企业。首个行业为纺织·面料，之后将扩展到材料·零部件·设备。"),
         ("用什么语言沟通？", "代表可以使用中文与韩文沟通，推荐依据也以中文与韩文提供。")],
    contact_h="联系我们", contact_p="欢迎用中文来信。", contact_extra="",
    ko_link="한국어 홈페이지",
)

L["zh-tw"] = dict(
    lang="zh-TW", og_locale="zh_TW",
    font='-apple-system,"PingFang TC","Microsoft JhengHei","Noto Sans TC","Source Han Sans TC","Apple SD Gothic Neo","Malgun Gothic",sans-serif',
    title="尋找韓國合作夥伴｜韓台企業B2B媒合平台（籌備中）｜GrowthOneLab",
    desc="GrowthOneLab正在籌備以企業資料與AI連結韓國與台灣企業的雙向B2B媒合平台，協助台灣企業尋找可靠的韓國供應商、製造商與合作夥伴。預計2027年下半年上線，現開放預先登記。",
    name="韓台企業B2B媒合平台（籌備中）",
    llms_title="중국어(번체·대만) 안내: 尋找韓國合作夥伴",
    llms_desc="대만 기업용 한국 파트너 찾기 안내와 사전 등록. 한·중 B2B 매칭 플랫폼은 준비 중",
    nav=["平台", "流程", "關於我們"], nav_label="頁面導覽", lang_label="語言",
    btn_register="預先登記", btn_how="了解媒合方式",
    badge="籌備中",
    h1="尋找可靠的韓國合作夥伴",
    sub="以企業資料與AI連結韓國與台灣企業的B2B媒合平台正在籌備中。我們將為尋找韓國供應商、製造商與合作夥伴的台灣企業，推薦附有依據的候選企業，並協助實地查核，直到簽約。",
    launch="平台預計2027年下半年上線。現在預先登記，上線消息將優先通知您。",
    why_h="為什麼需要這個平台",
    why=[("韓國企業資訊不容易找。", "韓國企業的資訊大多以韓文分散在韓國本地的入口網站，加上語言隔閡，很難從台灣比較與判斷。"),
         ("很難確認對方是否可靠。", "根據韓國貿易協會（2024年）調查，中華區企業認為最大的困難是缺乏韓國市場資訊（48.3%）。韓國供應商的產能與交期，也很難從台灣確認。"),
         ("AI回答正成為尋找供應商的新入口。", "越來越多採購人員透過AI搜尋尋找供應商，能在AI回答中被看見的企業，更容易被列入候選名單。")],
    steps_h="三個步驟，連結韓台企業",
    steps=[("GEO診斷", "檢查韓國企業在中文AI回答中是否被看見、如何被介紹。", "now", "韓國企業 · 顧問服務"),
           ("GEO準備（AX顧問）", "協助韓國企業建立能被中華區搜尋到的中文官網，進行生成式引擎優化（GEO），並將詢價回覆自動化。", "now", "韓國企業 · 顧問服務"),
           ("韓台企業媒合", "以企業資料與AI推薦交易可能性高的對象並附上依據，協助實地查核，直到簽約。", "soon", "籌備中 · 可預先登記")],
    steps_note="第①②步協助韓國企業在中文AI回答中被看見；第③步媒合平台正在籌備中。",
    how_h="上線後的媒合方式",
    how=["以企業資訊、標案與徵才資料整理韓國與中華區企業，只推薦經兩個以上來源查證的企業。",
         "從品項契合度、目前採購需求、企業可信度、AI搜尋能見度四個面向判斷交易可能性。",
         "每項推薦都附上註明出處的依據，提供中文與韓文版本。",
         "媒合後，在同一個畫面追蹤會面、樣品、洽談到簽約的進度。",
         "由曾管理中國6家法人損益、擔任台灣分公司總經理6年的代表與當地顧問，親自查核對方企業，包括韓國工廠的實地查核。",
         "首個產業為紡織・布料，之後將擴展到材料・零組件・設備。"],
    about_h="關於GrowthOneLab",
    about_p="GrowthOneLab（그로스원랩）是位於韓國首爾的顧問公司，為中小企業提供成長顧問、中華區市場拓展顧問與AI轉型（AX）顧問。",
    founder="代表 Okkyum Lee（이옥겸）", portrait_alt="GrowthOneLab代表 Okkyum Lee",
    facts=["曾派駐上海4年，統籌管理中國6家法人的損益。",
           "曾任台灣分公司總經理6年，營收由約10億韓元成長到約200億韓元。",
           "在SK集團旗下公司負責策略規劃與全球B2B行銷23年。",
           "國立政治大學MBA、上海交通大學EMBA。"],
    reg_h="預先登記",
    reg_intro="平台上線消息與首批媒合安排，將優先通知已登記的企業。只需填寫四個欄位。",
    f_company="公司名稱", f_industry="產業", f_partner="尋找的合作夥伴", f_contact="聯絡方式（Email、LINE或電話）",
    choose="請選擇",
    industries=["紡織・布料", "材料・零組件・設備", "食品", "美妝・生活用品", "其他"],
    partners=["韓國供應商・製造商", "韓國經銷商・進口商", "進入韓國市場的合作夥伴", "其他"],
    hidden="台灣企業 (/zh-tw/)", subject="[平台預先登記] 台灣企業 (zh-tw)",
    submit="送出登記", sending="傳送中…", ok_msg="登記完成。平台上線時，我們會優先通知您。",
    agree='<label><input type="checkbox" required><span>（必填）同意蒐集及利用個人資料。</span></label><details><summary>查看詳情</summary><ul><li>目的：登記確認聯絡與平台上線通知</li><li>項目：公司名稱、產業、尋找的合作夥伴、聯絡方式</li><li>保存期限：平台上線通知後1年（申請撤回後立即刪除）</li><li>提交內容儲存於Google試算表（Google LLC，美國）。</li><li>您可以不同意，但將無法完成登記。</li></ul><a href="/privacy/" hreflang="ko" lang="ko">個人資料處理方針（韓文）</a></details>', privacy='個人資料處理方針',
    out_msg="送出沒有成功。請複製以下內容寄至 founder@growthonelab.com，或用郵件程式寄出。",
    copy="複製內容", copied="已複製", mail_btn="用郵件程式寄出",
    faq_h="常見問題",
    faq=[("平台什麼時候上線？", "預計2027年下半年上線。確定日期後，將優先通知已預先登記的企業。"),
         ("預先登記後可以馬上媒合嗎？", "還不行。預先登記是為了優先收到上線消息與首批媒合安排。平台目前仍在籌備中。"),
         ("什麼是生成式引擎優化（GEO）？", "生成式引擎優化（GEO）是讓企業官網與內容，在AI搜尋、AI助理產生回答時被找到並引用。我們協助韓國企業在中文AI回答中被看見，讓台灣採購人員更容易找到可靠的韓國供應商。"),
         ("哪些企業適合登記？", "正在尋找韓國供應商、製造商或合作夥伴的台灣企業，以及希望進入韓國市場的台灣企業。首個產業為紡織・布料，之後將擴展到材料・零組件・設備。"),
         ("用什麼語言溝通？", "代表可以用中文與韓文溝通，推薦依據也會以中文與韓文提供。")],
    contact_h="聯絡我們", contact_p="歡迎以中文來信。", contact_extra="",
    ko_link="한국어 홈페이지",
)

L["zh-hk"] = dict(
    lang="zh-HK", og_locale="zh_HK",
    font='-apple-system,"PingFang HK","PingFang TC","Microsoft JhengHei","Noto Sans HK","Noto Sans TC","Apple SD Gothic Neo","Malgun Gothic",sans-serif',
    title="尋找韓國合作伙伴｜韓國與港澳企業B2B配對平台（籌備中）｜GrowthOneLab",
    desc="GrowthOneLab正在籌備以企業數據與AI連結韓國與香港、澳門企業的雙向B2B配對平台，協助港澳企業尋找可靠的韓國供應商、製造商及合作伙伴。預計2027年下半年推出，現接受預先登記。",
    name="韓國與港澳企業B2B配對平台（籌備中）",
    llms_title="중국어(번체·홍콩·마카오) 안내: 尋找韓國合作伙伴",
    llms_desc="홍콩·마카오 기업용 한국 파트너 찾기 안내와 사전 등록. 한·중 B2B 매칭 플랫폼은 준비 중",
    nav=["平台", "流程", "關於我們"], nav_label="頁面導覽", lang_label="語言",
    btn_register="預先登記", btn_how="了解配對方式",
    badge="籌備中",
    h1="尋找可靠的韓國合作伙伴",
    sub="以企業數據與AI連結韓國與香港、澳門企業的B2B配對平台正在籌備中。我們將為尋找韓國供應商、製造商及合作伙伴的港澳企業，推薦附有依據的候選企業，並協助實地核實，直至簽約。",
    launch="平台預計2027年下半年推出。現在預先登記，推出消息將優先通知閣下。",
    why_h="為甚麼需要這個平台",
    why=[("韓國企業資訊不易找到。", "韓國企業的資訊大多以韓文分散在韓國本地的入口網站，加上語言障礙，難以從港澳比較和判斷。"),
         ("難以確認對方是否可靠。", "根據韓國貿易協會（2024年）調查，中華區企業認為最大困難是缺乏韓國市場資訊（48.3%）。韓國供應商的產能與交貨期，亦難以在港澳確認。"),
         ("AI回答正成為尋找供應商的新渠道。", "越來越多採購人員透過AI搜尋物色供應商，能在AI回答中被看見的企業，更容易進入候選名單。")],
    steps_h="三個步驟，連結韓國與港澳企業",
    steps=[("GEO診斷", "檢查韓國企業在中文AI回答中是否被看見、如何被介紹。", "now", "韓國企業 · 顧問服務"),
           ("GEO準備（AX顧問）", "協助韓國企業建立能被中華區搜尋到的中文網站，進行生成式引擎優化（GEO），並把查詢回覆自動化。", "now", "韓國企業 · 顧問服務"),
           ("韓國與港澳企業配對", "以企業數據與AI推薦交易可能性高的對象並附上依據，協助實地核實，直至簽約。", "soon", "籌備中 · 可預先登記")],
    steps_note="第①②步協助韓國企業在中文AI回答中被看見；第③步配對平台正在籌備中。",
    how_h="推出後的配對方式",
    how=["以企業資料、招標及招聘數據整理韓國與中華區企業，只推薦經兩個以上來源核實的企業。",
         "從產品匹配度、現時採購需求、企業可信度、AI搜尋可見度四方面判斷交易可能性。",
         "每項推薦均附上註明出處的依據，提供中文及韓文版本。",
         "配對後，在同一畫面跟進會面、樣辦、洽談至簽約的進度。",
         "由曾管理中國6家法人損益、出任台灣分公司總經理6年的代表與當地顧問，親自核實對方企業，包括韓國工廠的實地核實。",
         "首個行業為紡織・面料，其後擴展至物料・零部件・設備。"],
    about_h="關於GrowthOneLab",
    about_p="GrowthOneLab（그로스원랩）是一家位於韓國首爾的顧問公司，為中小企業提供增長顧問、中華區市場拓展顧問及AI轉型（AX）顧問。",
    founder="代表 Okkyum Lee（이옥겸）", portrait_alt="GrowthOneLab代表 Okkyum Lee",
    facts=["曾派駐上海4年，統籌管理中國6家法人的損益。",
           "曾任台灣分公司總經理6年，營業額由約10億韓圜增長至約200億韓圜。",
           "在SK集團旗下公司負責策略規劃及環球B2B市場推廣23年。",
           "台灣國立政治大學MBA、上海交通大學EMBA。"],
    reg_h="預先登記",
    reg_intro="平台推出消息及首批配對安排，將優先通知已登記的企業。只需填寫四項資料。",
    f_company="公司名稱", f_industry="行業", f_partner="尋找的合作伙伴", f_contact="聯絡方法（電郵、WhatsApp、微信或電話）",
    choose="請選擇",
    industries=["紡織・面料", "物料・零部件・設備", "食品", "化妝品・日用品", "其他"],
    partners=["韓國供應商・製造商", "韓國分銷商・進口商", "進軍韓國市場的合作伙伴", "其他"],
    hidden="港澳企業 (/zh-hk/)", subject="[平台預先登記] 港澳企業 (zh-hk)",
    submit="提交登記", sending="傳送中…", ok_msg="登記完成。平台推出時，我們會優先通知閣下。",
    agree='<label><input type="checkbox" required><span>（必填）同意收集及使用個人資料。</span></label><details><summary>查看詳情</summary><ul><li>目的：登記確認聯絡及平台推出通知</li><li>項目：公司名稱、行業、尋找的合作夥伴、聯絡方法</li><li>保存期限：平台推出通知後1年（申請撤回後即時刪除）</li><li>提交內容儲存於Google試算表（Google LLC，美國）。</li><li>閣下可以不同意，但將無法完成登記。</li></ul><a href="/privacy/" hreflang="ko" lang="ko">個人資料私隱政策（韓文）</a></details>', privacy='個人資料私隱政策',
    out_msg="提交未能完成。請複製以下內容發送至 founder@growthonelab.com，或用電郵程式發送。",
    copy="複製內容", copied="已複製", mail_btn="用電郵程式發送",
    faq_h="常見問題",
    faq=[("平台何時推出？", "預計2027年下半年推出。確定日期後，將優先通知已預先登記的企業。"),
         ("預先登記後可以即時配對嗎？", "暫時未可以。預先登記是為了優先收到推出消息及首批配對安排。平台目前仍在籌備中。"),
         ("甚麼是生成式引擎優化（GEO）？", "生成式引擎優化（GEO）是令企業網站及內容在AI搜尋、AI助理生成回答時被找到並引用。我們協助韓國企業在中文AI回答中被看見，讓港澳採購人員更容易找到可靠的韓國供應商。"),
         ("哪些企業適合登記？", "正在物色韓國供應商、製造商或合作伙伴的香港及澳門企業，以及希望進軍韓國市場的港澳企業。首個行業為紡織・面料，其後擴展至物料・零部件・設備。"),
         ("用甚麼語言溝通？", "代表可以用中文（普通話）及韓文溝通，推薦依據亦會以中文及韓文提供。")],
    contact_h="聯絡我們", contact_p="歡迎以中文來信。", contact_extra="",
    ko_link="한국어 홈페이지",
)

CSS = """
:root{--bg:#0B1220;--panel:#111B2E;--panel2:#16223A;--line:#22304D;--line2:#2C3B5C;--text:#F5F7FA;--sub:#B4BED0;--mute:#8E9AB0;--y:#E6FF3F;--g:#3CF0A0;--r:14px}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--text);font-family:var(--font);font-size:17px;line-height:1.8;overflow-wrap:break-word;line-break:strict;-webkit-font-smoothing:antialiased}
a{color:inherit} img{display:block;max-width:100%;height:auto}
:focus-visible{outline:2px solid var(--y);outline-offset:3px;border-radius:6px}
.wrap{max-width:1080px;margin:0 auto;padding:0 28px}
.top{position:sticky;top:0;z-index:50;background:rgba(11,18,32,.88);backdrop-filter:blur(14px);border-bottom:1px solid var(--line)}
.top .wrap{display:flex;align-items:center;gap:26px;height:68px}
.logo{display:flex;align-items:center;gap:10px;text-decoration:none;margin-right:auto}
.logo b{font-size:18px;font-weight:800;letter-spacing:-.01em}
.top nav{display:flex;gap:24px}
.top nav a{font-size:15px;font-weight:600;color:var(--sub);text-decoration:none}
.top nav a:hover{color:var(--text)}
.langs{display:flex;gap:4px;font-size:13.5px}
.langs a{padding:4px 8px;border-radius:7px;color:var(--mute);text-decoration:none;border:1px solid transparent}
.langs a:hover{color:var(--text)}
.langs a[aria-current]{color:var(--text);border-color:var(--line2)}
.btn{display:inline-flex;align-items:center;justify-content:center;background:var(--y);color:#0B1220;text-decoration:none;font-weight:800;font-size:15px;padding:11px 20px;border-radius:10px;border:0;cursor:pointer;font-family:inherit}
.btn.line{background:transparent;color:var(--text);box-shadow:inset 0 0 0 1px var(--line2)}
.hero{padding:72px 0 56px;border-bottom:1px solid var(--line);background:radial-gradient(ellipse at 20% 0%,rgba(230,255,63,.07),transparent 55%)}
.badge{display:inline-block;font-size:13.5px;font-weight:800;padding:4px 12px;border-radius:999px;border:1px solid var(--line2);color:var(--sub);line-height:1.6}
.badge.soon{color:var(--y);border-color:rgba(230,255,63,.5)}
.badge.now{color:var(--g);border-color:rgba(60,240,160,.45)}
.hero h1{margin:18px 0 18px;font-size:clamp(32px,5vw,54px);line-height:1.25;font-weight:800;letter-spacing:-.01em}
.hero .sub{max-width:760px;color:var(--sub);font-size:18.5px;margin:0 0 28px}
.act{display:flex;gap:10px;flex-wrap:wrap}
.launch{margin:18px 0 0;color:var(--mute);font-size:15px}
.sec{padding:64px 0;border-bottom:1px solid var(--line);scroll-margin-top:70px}
.sec h2{margin:0 0 22px;font-size:clamp(24px,2.8vw,32px);font-weight:800;line-height:1.35}
.cards{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
.cards li{border:1px solid var(--line);border-radius:16px;background:var(--panel);padding:24px;display:flex;flex-direction:column;align-items:flex-start}
.cards li.next{border:1px dashed rgba(230,255,63,.45);background:linear-gradient(160deg,rgba(230,255,63,.06),transparent 60%)}
.cards b,.cards h3{display:block;margin:0 0 8px;font-size:18.5px;font-weight:800;color:var(--text)}
.cards p{margin:0 0 14px;color:var(--sub);font-size:15.5px;line-height:1.75}
.cards .badge{margin-top:auto}
.no{display:grid;place-items:center;width:34px;height:34px;border-radius:50%;border:1px solid var(--line2);font-weight:800;color:var(--y);margin-bottom:14px}
.note{margin:18px 0 0;color:var(--mute);font-size:15px}
.list{margin:0;padding-left:22px;max-width:820px}
.list li{margin-bottom:8px;color:#DCE2EC}
.about{display:grid;grid-template-columns:240px 1fr;gap:36px;align-items:start}
.about img{border-radius:16px;border:1px solid var(--line)}
.about p{margin:0 0 14px;color:#DCE2EC}
.about .who{font-weight:800;color:var(--text);margin-top:20px}
form{max-width:640px;background:var(--panel);border:1px solid var(--line);border-radius:18px;padding:30px}
label{display:block;font-size:14.5px;font-weight:700;margin:0 0 6px;color:var(--sub)}
.f{margin-bottom:16px}
input,select{width:100%;font:inherit;font-size:16px;padding:12px 14px;border:1px solid var(--line2);border-radius:12px;background:var(--bg);color:var(--text)}
input:focus,select:focus{outline:none;border-color:var(--y)}
form>.btn{width:100%;padding:15px;font-size:16px}
.agree{font-size:13.5px;color:var(--mute);margin:12px 0 0}
.consent{font-size:14px;color:var(--sub,#555);margin:14px 0 16px}.consent label{display:flex;gap:9px;align-items:flex-start;cursor:pointer;line-height:1.5}.consent input[type=checkbox]{width:18px;height:18px;margin:2px 0 0;padding:0;flex:none}.consent details{margin:6px 0 0 27px;font-size:13.5px;color:var(--mute)}.consent summary{cursor:pointer;text-decoration:underline;text-underline-offset:3px}.consent ul{margin:6px 0 4px;padding-left:18px}.consent a{color:inherit}
.hp{position:absolute;left:-10000px;width:1px;height:1px;overflow:hidden}
.reg-out{display:none;margin-top:16px;padding:16px;border:1px solid var(--line2);border-radius:12px;background:var(--bg)}
.reg-out p{margin:0 0 10px;font-size:14.5px;color:var(--y);font-weight:700;line-height:1.7}
.reg-out pre{white-space:pre-wrap;word-break:break-all;margin:0 0 12px;font:inherit;font-size:14.5px;line-height:1.7;color:var(--sub)}
.reg-out .row{display:flex;gap:8px;flex-wrap:wrap}
.reg-out .btn{padding:10px 16px;font-size:14px}
.q{margin:26px 0 6px;font-weight:800;font-size:17.5px}
.qa p{margin:0;color:#DCE2EC;max-width:820px}
.mail{font-size:22px;font-weight:800;color:var(--y)}
footer{padding:30px 0 44px;font-size:13.5px;color:var(--mute)}
footer .wrap{display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap}
footer a{color:inherit;text-underline-offset:3px}
@media (max-width:820px){
  .wrap{padding:0 20px}
  .top .wrap{gap:10px}
  .top nav{display:none}
  .top .btn{padding:8px 13px;font-size:14px}
  .langs{font-size:12.5px}.langs a{padding:3px 5px}
  .hero{padding:44px 0 40px}
  .cards{grid-template-columns:1fr}
  .about{grid-template-columns:1fr}.about img{max-width:200px}
  form{padding:22px}
  .sec{padding:48px 0}
}
@media (max-width:420px){.logo b{display:none}}
"""

JS = """
(function(){
  /* 구글 시트로 바로 등록(INQ). 주소가 비었거나 실패하면 내용 복사·메일로 안내 */
  var INQ='https://script.google.com/macros/s/AKfycbyqXKN0HY2-BnDwvt_2lkpMMW-WcjMgPAL-wtRM4J93CALi9bXb3HUkdMlbwwkykhS4/exec';
  var MAP={page:'구분',company:'회사명',industry:'업종',partner:'찾는 파트너',contact:'연락처'};
  var us='';try{us=new URLSearchParams(location.search).get('utm_source')||'';}catch(e){}
  var forms=document.querySelectorAll('form.reg');
  for(var k=0;k<forms.length;k++)forms[k].addEventListener('submit',function(e){
    e.preventDefault();
    var f=this,lines=[],fd=new URLSearchParams(),els=f.querySelectorAll('input,select'),btn=f.querySelector('button[type=submit]');
    if(f.botcheck&&f.botcheck.value)return;
    for(var n=0;n<els.length;n++){var el=els[n];if(!el.name||el.name==='botcheck')continue;var lab=el.id?f.querySelector('label[for="'+el.id+'"]'):null;lines.push((lab?lab.textContent:el.name)+': '+(el.value||'-'));if(el.value)fd.append(MAP[el.name]||el.name,el.value);}
    fd.set('구분','중화권 사전 등록 · '+(fd.get('구분')||''));fd.set('페이지',location.pathname);if(us)fd.set('utm_source',us);
    var body=lines.join('\\n'),mail='mailto:founder@growthonelab.com?subject='+encodeURIComponent(f.getAttribute('data-subject'))+'&body='+encodeURIComponent(body);
    var out=f.querySelector('.reg-out'),msg=out.querySelector('p'),failMsg=msg.getAttribute('data-fail')||msg.textContent;msg.setAttribute('data-fail',failMsg);
    function fallback(){msg.textContent=failMsg;out.querySelector('pre').textContent=body;out.querySelector('pre').style.display='';out.querySelector('.row').style.display='';out.querySelector('[data-mail]').setAttribute('href',mail);out.style.display='block';}
    if(!INQ){fallback();try{gtag('event','generate_lead',{method:'platform_preregister',side:f.getAttribute('data-side')});}catch(err){}location.href=mail;return;}
    if(btn.disabled)return;var label=btn.textContent;btn.disabled=true;btn.textContent=f.getAttribute('data-sending');out.style.display='none';
    fetch(INQ,{method:'POST',body:fd}).then(function(r){return r.json();}).then(function(j){
      if(!j||!j.ok)throw new Error('not ok');
      msg.textContent=f.getAttribute('data-ok');out.querySelector('pre').style.display='none';out.querySelector('.row').style.display='none';out.style.display='block';f.reset();
      try{gtag('event','generate_lead',{method:'platform_preregister_sheet',side:f.getAttribute('data-side')});}catch(err){}
    }).catch(function(){fallback();try{gtag('event','lead_form_error',{form:'zh'});}catch(err){}}).then(function(){btn.disabled=false;btn.textContent=label;});
  });
  document.addEventListener('click',function(e){
    var b=e.target.closest('[data-copy]');if(!b)return;
    var t=b.closest('.reg-out').querySelector('pre').textContent,done=b.getAttribute('data-done');
    function ok(){b.textContent=done;}
    function fallback(){var ta=document.createElement('textarea');ta.value=t;document.body.appendChild(ta);ta.select();try{document.execCommand('copy');ok();}catch(x){}document.body.removeChild(ta);}
    if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(t).then(ok,fallback);else fallback();
  });
})();
"""

PAGE = Template("""<!DOCTYPE html>
<html lang="$lang">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>$title_attr</title>
<meta name="description" content="$desc_attr">
<link rel="canonical" href="$url">
$alternates
$icon
<meta property="og:type" content="website">
<meta property="og:site_name" content="GrowthOneLab">
<meta property="og:title" content="$title_attr">
<meta property="og:description" content="$desc_attr">
<meta property="og:url" content="$url">
<meta property="og:locale" content="$og_locale">
<meta property="og:image" content="$site/images/og-default.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">$ld</script>
<!-- GA4: 실제 사이트에서만 기록, ?notrack=1 로 연 브라우저는 제외, &#38;·&amp; 로 깨진 utm 링크는 바로잡는다 (index.html 머리말과 같은 규칙) -->
<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}(function(){try{var h=location.hash.slice(1),q=location.search.slice(1);if(h.indexOf('utm_')<0&&!/(^|&)amp;/.test(q))return;var id=(h.match(/(?:^|#)([a-z]\d{2})$$/)||[])[1]||'',seen={},out=[];(q+'&'+h.replace(/(?:^|#)[a-z]\d{2}$$/,'')).split(/[&;]/).forEach(function(x){var k=x.split('=')[0];if(x.indexOf('=')>0&&/^[A-Za-z_][\w-]*$$/.test(k)&&!seen[k]){seen[k]=1;out.push(x);}});if(!id)id=(out.join('&').match(/(?:^|&)utm_campaign=([a-z]\d{2})_/)||[])[1]||'';if(location.pathname!=='/')id='';history.replaceState(null,'',location.pathname+(out.length?'?'+out.join('&'):'')+(id?'#'+id:''));}catch(e){}})();(function(id){try{var nq=location.search;if(/[?&]notrack=1(&|$$)/.test(nq))localStorage.setItem('go_notrack','1');if(/[?&]notrack=0(&|$$)/.test(nq))localStorage.removeItem('go_notrack');if(localStorage.getItem('go_notrack')==='1')return;}catch(e){}if(!/(^|\.)growthonelab\.com$$/.test(location.hostname))return;var s=document.createElement('script');s.async=true;s.src='https://www.googletagmanager.com/gtag/js?id='+id;document.head.appendChild(s);gtag('js',new Date());gtag('config',id);})('$ga');</script>
<style>:root{--font:$font}$css</style>
</head>
<body>
<header class="top"><div class="wrap">
  <a class="logo" href="/$code/" aria-label="GrowthOneLab">
    <svg width="30" height="30" viewBox="0 0 30 30" aria-hidden="true"><rect x="1" y="1" width="28" height="28" rx="8" fill="none" stroke="#2C3B5C" stroke-width="1.5"/><path d="M5 22L10 17L14 20L20 15V6L16.5 9.5" fill="none" stroke="#E6FF3F" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>
    <b>GrowthOneLab</b></a>
  <nav aria-label="$nav_label"><a href="#how">$nav0</a><a href="#steps">$nav1</a><a href="#about">$nav2</a></nav>
  <div class="langs" role="group" aria-label="$lang_label">$switch</div>
  <a class="btn" href="#register">$btn_register</a>
</div></header>
<main>
<section class="hero"><div class="wrap">
  <span class="badge soon">$badge</span>
  <h1>$h1</h1>
  <p class="sub">$sub</p>
  <div class="act"><a class="btn" href="#register">$btn_register</a><a class="btn line" href="#how">$btn_how</a></div>
  <p class="launch">$launch</p>
</div></section>
<section class="sec" id="why"><div class="wrap">
  <h2>$why_h</h2>
  <ul class="cards">$why</ul>
</div></section>
<section class="sec" id="steps"><div class="wrap">
  <h2>$steps_h</h2>
  <ol class="cards">$steps</ol>
  <p class="note">$steps_note</p>
</div></section>
<section class="sec" id="how"><div class="wrap">
  <h2>$how_h</h2>
  <ul class="list">$how</ul>
</div></section>
<section class="sec" id="register"><div class="wrap">
  <h2>$reg_h</h2>
  <p>$reg_intro</p>
  <form class="reg" action="mailto:founder@growthonelab.com" method="post" enctype="text/plain" data-subject="$subject" data-side="$code" data-ok="$ok_msg" data-sending="$sending">
    <div class="hp" aria-hidden="true"><input name="botcheck" tabindex="-1" autocomplete="off"></div>
    <input type="hidden" name="page" value="$hidden">
    <div class="f"><label for="r-c">$f_company</label><input id="r-c" name="company" autocomplete="organization" required></div>
    <div class="f"><label for="r-i">$f_industry</label><select id="r-i" name="industry" required><option value="">$choose</option>$industries</select></div>
    <div class="f"><label for="r-p">$f_partner</label><select id="r-p" name="partner" required><option value="">$choose</option>$partners</select></div>
    <div class="f"><label for="r-t">$f_contact</label><input id="r-t" name="contact" required></div>
    <div class="agree consent">$agree</div>
    <button class="btn" type="submit">$submit</button>
    <div class="reg-out" role="status"><p>$out_msg</p><pre></pre><div class="row"><button class="btn line" type="button" data-copy data-done="$copied">$copy</button><a class="btn line" data-mail href="mailto:founder@growthonelab.com">$mail_btn</a></div></div>
  </form>
</div></section>
<section class="sec" id="about"><div class="wrap">
  <h2>$about_h</h2>
  <div class="about">
    <img src="/card/portrait.jpg" alt="$portrait_alt" width="720" height="864" loading="lazy">
    <div><p>$about_p</p><p class="who">$founder</p><ul class="list">$facts</ul></div>
  </div>
</div></section>
<section class="sec qa" id="faq"><div class="wrap">
  <h2>$faq_h</h2>
  $faq
</div></section>
<section class="sec" id="contact"><div class="wrap">
  <h2>$contact_h</h2>
  <p><a class="mail" href="mailto:$email">$email</a></p>
  <p>$contact_p</p>$contact_extra
</div></section>
</main>
<footer><div class="wrap"><span>GrowthOneLab（그로스원랩）· $founder</span><span><a href="mailto:$email">$email</a> · <a href="/" hreflang="ko" lang="ko">$ko_link</a> · <a href="/privacy/" hreflang="ko" lang="ko"><b>$privacy</b></a></span></div></footer>
<script>$js</script>
</body>
</html>
""")


def build(root, site, ga_id, icon, email, org_id):
    """세 페이지를 쓰고 [(주소, llms 제목, llms 설명), ...] 을 돌려준다."""
    today = datetime.date.today().isoformat()
    alternates = "\n".join(
        [f'<link rel="alternate" hreflang="ko" href="{site}/">'] +
        [f'<link rel="alternate" hreflang="{h}" href="{site}/{c}/">' for c, h, _ in SWITCH] +
        [f'<link rel="alternate" hreflang="x-default" href="{site}/">'])
    out = []
    for code in ORDER:
        d = L[code]
        url = f"{site}/{code}/"
        switch = "".join(f'<a href="/{c}/" hreflang="{h}" lang="{h}"' + (' aria-current="page"' if c == code else "") + f">{n}</a>"
                         for c, h, n in SWITCH) + '<a href="/" hreflang="ko" lang="ko">한국어</a>'
        why = "".join(f"<li><b>{b}</b><p>{t}</p></li>" for b, t in d["why"])
        steps = "".join(('<li class="next">' if k == "soon" else "<li>") + f'<span class="no">{i}</span><h3>{h}</h3><p>{t}</p>'
                        f'<span class="badge {k}">{bd}</span></li>' for i, (h, t, k, bd) in enumerate(d["steps"], 1))
        faq_html = "".join(f'<p class="q">Q. {q}</p><p>{a}</p>' for q, a in d["faq"])
        ld = [{"@context": "https://schema.org", "@type": "WebPage", "url": url, "name": d["name"], "description": d["desc"],
               "inLanguage": d["lang"], "dateModified": today, "about": {"@id": org_id}, "publisher": {"@id": org_id}},
              {"@context": "https://schema.org", "@type": "FAQPage", "url": url, "inLanguage": d["lang"], "mainEntity": [
                  {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in d["faq"]]}]
        page = PAGE.substitute(
            lang=d["lang"], og_locale=d["og_locale"], font=d["font"], css=CSS, js=JS, code=code, site=site, url=url, ga=ga_id,
            icon=icon, alternates=alternates, email=email,
            title_attr=html.escape(d["title"]), desc_attr=html.escape(d["desc"]),
            ld=json.dumps(ld, ensure_ascii=False).replace("</", "<\\/"),
            nav_label=d["nav_label"], nav0=d["nav"][0], nav1=d["nav"][1], nav2=d["nav"][2], lang_label=d["lang_label"], switch=switch,
            btn_register=d["btn_register"], btn_how=d["btn_how"], badge=d["badge"], h1=d["h1"], sub=d["sub"], launch=d["launch"],
            why_h=d["why_h"], why=why, steps_h=d["steps_h"], steps=steps, steps_note=d["steps_note"],
            how_h=d["how_h"], how="".join(f"<li>{x}</li>" for x in d["how"]),
            reg_h=d["reg_h"], reg_intro=d["reg_intro"], subject=html.escape(d["subject"]), hidden=html.escape(d["hidden"]),
            f_company=d["f_company"], f_industry=d["f_industry"], f_partner=d["f_partner"], f_contact=d["f_contact"], choose=d["choose"],
            industries="".join(f"<option>{x}</option>" for x in d["industries"]),
            partners="".join(f"<option>{x}</option>" for x in d["partners"]),
            submit=d["submit"], sending=d["sending"], ok_msg=html.escape(d["ok_msg"]), agree=d["agree"], out_msg=d["out_msg"], copy=d["copy"], copied=d["copied"], mail_btn=d["mail_btn"],
            about_h=d["about_h"], about_p=d["about_p"], founder=d["founder"], portrait_alt=html.escape(d["portrait_alt"]),
            facts="".join(f"<li>{x}</li>" for x in d["facts"]),
            faq_h=d["faq_h"], faq=faq_html, contact_h=d["contact_h"], contact_p=d["contact_p"],
            contact_extra=(f"\n  <p>{d['contact_extra']}</p>" if d["contact_extra"] else ""), ko_link=d["ko_link"], privacy=d["privacy"])
        path = root / code / "index.html"
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(page)
        out.append((f"/{code}/", d["llms_title"], d["llms_desc"]))
    return out
