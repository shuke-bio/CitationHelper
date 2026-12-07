"""生成期刊模板库 data/templates.json。

模板 = 标签序列。每个 token 支持 lead（分隔符）、prefix/suffix（紧贴的括号）、
italic / bold（富文本输出时生效）。
"""
from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def T(tag: str, lead: str = "", prefix: str = "", suffix: str = "",
      italic: bool = False, bold: bool = False, text: str = "",
      strip: bool = False) -> dict:
    d: dict = {"tag": tag}
    if lead:
        d["lead"] = lead
    if prefix:
        d["prefix"] = prefix
    if suffix:
        d["suffix"] = suffix
    if italic:
        d["italic"] = True
    if bold:
        d["bold"] = True
    if text:
        d["text"] = text
    if strip:
        d["strip_periods"] = True
    return d


# ---------------- 作者样式 ----------------
S = {
    # ASPB：Smith JA, Jones B, Wang C
    "aspb": dict(name_order="family_first", initial_dot="none", sep=", ",
                 max_count=10, et_al="et al.", no_et_al_below=11, cjk_sep=", "),
    # ASPB 全列
    "aspb_all": dict(name_order="family_first", initial_dot="none", sep=", "),
    # Wiley 标准：Smith, J.A., Jones, B. and Wang, C.
    "wiley": dict(name_order="family_first", initial_dot="dot", sep=", ",
                  last_sep=" and ", max_count=6, et_al="et al.", no_et_al_below=7),
    "wiley3": dict(name_order="family_first", initial_dot="dot", sep=", ",
                   last_sep=" and ", max_count=3, et_al="et al.", no_et_al_below=4),
    "wiley_amp": dict(name_order="family_first", initial_dot="dot", sep=", ",
                      last_sep=" & ", oxford_comma=True, max_count=6,
                      et_al="et al.", no_et_al_below=7),
    "wiley_amp2": dict(name_order="family_first", initial_dot="dot", sep=", ",
                       last_sep=" & ", max_count=6,
                       et_al="et al.", no_et_al_below=7),
    # Springer：Smith, J.A., Jones, B., Wang, C.
    "springer": dict(name_order="family_first", initial_dot="dot", sep=", ",
                     max_count=6, et_al="et al.", no_et_al_below=7),
    # Elsevier：Smith JA, Jones B, Wang C
    "elsevier": dict(name_order="family_first", initial_dot="none", sep=", ",
                     max_count=6, et_al="et al.", no_et_al_below=7),
    # OUP：Smith, J.A., Jones, B. and Wang, C.
    "oup": dict(name_order="family_first", initial_dot="dot", sep=", ",
                last_sep=" and ", max_count=6, et_al="et al.", no_et_al_below=7),
    # Frontiers：Smith, J. A., Jones, B. and Wang, C.
    "frontiers": dict(name_order="family_first", initial_dot="dot_space", sep=", ",
                      last_sep=" and ", max_count=0, et_al="et al."),
    # Cell Press：Smith, J.A., Jones, B., and Wang, C.
    "cell": dict(name_order="family_first", initial_dot="dot", sep=", ",
                 last_sep=", and ", max_count=0, et_al="et al."),
    # Nature：Smith, J. A., Jones, B. & Wang, C.
    "nature": dict(name_order="family_first", initial_dot="dot_space", sep=", ",
                   last_sep=" & ", oxford_comma=False, max_count=5, et_al="et al.",
                   no_et_al_below=6),
    # ACS：Smith, J. A.; Jones, B.; Wang, C.
    "acs": dict(name_order="family_first", initial_dot="dot_space", sep="; ",
                max_count=0, et_al="et al."),
    # GB/T 7714：SMITH J A, JONES B, WANG C
    "gbt": dict(name_order="family_first", initial_dot="space", family_upper=True,
                sep=", ", max_count=3, et_al="et al.", et_al_cjk="等",
                cjk_sep=", ", no_et_al_below=4),
    # 中文期刊全列：张三, 李四, 王五, 赵六
    "cn_all": dict(name_order="family_first", sep=", ", cjk_sep=", ", max_count=0),
    # 中文期刊 3 位截断
    "cn3": dict(name_order="family_first", sep=", ", cjk_sep=", ",
                max_count=3, et_al="et al.", et_al_cjk="等", no_et_al_below=4),
}


# ---------------- 模板族 ----------------
def aspb(journal_tag="journal_abbr", period=True):
    t = [
        T("authors"),
        T("year", lead=" ", prefix="(", suffix=")"),
        T("title", lead=" "),
        T(journal_tag, lead=". ", italic=True, strip=True),
        T("volume", lead=" "),
        T("pages", lead=": "),
    ]
    if period:
        t.append(T("text", text="."))
    return t


def wiley(journal_tag="journal_abbr", comma_after_journal=False):
    return [
        T("authors"),
        T("year", lead=" ", prefix="(", suffix=")"),
        T("title", lead=" "),
        T(journal_tag, lead=". ", italic=True,
          suffix=", " if comma_after_journal else ""),
        T("volume", lead="" if comma_after_journal else " "),
        T("pages", lead=", " if comma_after_journal else ": "),
        T("text", text="."),
    ]


def springer(journal_tag="journal_abbr", colon_space=True):
    return [
        T("authors"),
        T("year", lead=" ", prefix="(", suffix=")"),
        T("title", lead=" "),
        T(journal_tag, lead=". ", strip=True),
        T("volume", lead=" "),
        T("pages", lead=": " if colon_space else ":"),
        T("text", text="."),
    ]


def elsevier(journal_tag="journal_abbr"):
    return [
        T("authors"),
        T("year", lead=" ", prefix="(", suffix=")"),
        T("title", lead=" "),
        T(journal_tag, lead=". ", strip=True),
        T("volume", lead=" "),
        T("pages", lead=": "),
        T("text", text="."),
    ]


def cell_press(journal_tag="journal_abbr", year_period=True):
    return [
        T("authors"),
        T("year", lead=" ", prefix="(", suffix=")"),
        T("title", lead=". " if year_period else " "),
        T(journal_tag, lead=". ", italic=True),
        T("volume", lead=" "),
        T("pages", lead=", "),
        T("text", text="."),
    ]


def nature(journal_tag="journal_abbr"):
    return [
        T("authors"),
        T("title", lead=" "),
        T(journal_tag, lead=". ", italic=True),
        T("volume", lead=" "),
        T("pages", lead=", "),
        T("year", lead=" ", prefix="(", suffix=")"),
        T("text", text="."),
    ]


def acs(journal_tag="journal_abbr"):
    return [
        T("authors"),
        T("title", lead=". "),
        T(journal_tag, lead=". ", italic=True),
        T("year", lead=" "),
        T("volume", lead=", "),
        T("pages", lead=", "),
        T("text", text="."),
    ]


def gbt_cn(journal_tag="journal"):
    return [
        T("authors"),
        T("title", lead=". "),
        T("type_mark"),
        T(journal_tag, lead=". "),
        T("year", lead=", "),
        T("volume", lead=", "),
        T("issue", prefix="(", suffix=")"),
        T("pages", lead=": "),
        T("text", text="."),
    ]


def annual_reviews(journal_tag="journal_abbr"):
    return [
        T("authors"),
        T("year", lead=" ", prefix="(", suffix=")"),
        T("title", lead=" "),
        T(journal_tag, lead=". ", italic=True),
        T("volume", lead=" "),
        T("pages", lead=": "),
        T("text", text="."),
    ]


def vancouver(journal_tag="journal_abbr"):
    """Vancouver / BMC：Smith JA, Jones B. Title. Journal. 2020;20:123."""
    return [
        T("authors"),
        T("title", lead=". "),
        T(journal_tag, lead=". ", strip=True),
        T("year", lead=". "),
        T("volume", lead=";"),
        T("pages", lead=":"),
        T("text", text="."),
    ]


# ---------------- 期刊清单 ----------------
def J(jid, name, cn, group, full, abbr, style, template, note, sample,
      italic_journal=True):
    # GB/T 7714 与中文期刊惯例：刊名不加斜体
    if jid.startswith("cn-") or jid == "gbt7714":
        italic_journal = False
    st = dict(S[style]) if isinstance(style, str) else dict(style)
    return dict(id=jid, name=name, name_cn=cn, group=group, journal_full=full,
                journal_abbr=abbr, author_style=st, template=template,
                note=note, sample=sample,
                options={"italic_journal": italic_journal})


ITEMS = [
    # ================= SCI 一区（中科院 2025） =================
    J("plant-cell", "Plant Cell", "植物细胞", "SCI 一区（中科院 2025）",
      "The Plant Cell", "Plant Cell", "aspb", aspb(),
      "ASPB 风格：作者姓+名缩写无点，年份括号，刊名缩写斜体，卷: 页。",
      "Smith JA, Jones B, Wang C (2020) Article title here. Plant Cell 32: 123–130."),
    J("plant-physiology", "Plant Physiology", "植物生理学", "SCI 一区（中科院 2025）",
      "Plant Physiology", "Plant Physiol", "aspb", aspb(),
      "ASPB 风格：与 Plant Cell 相同，刊名缩写去句点。",
      "Smith JA, Jones B, Wang C (2020) Article title here. Plant Physiol 182: 123–130."),
    J("new-phytologist", "New Phytologist", "新植物学家", "SCI 一区（中科院 2025）",
      "New Phytologist", "New Phytol",
      dict(S["wiley"], min_count=11, max_count=10, no_et_al_below=0), wiley("journal"),
      "Wiley 风格：年份括号，刊名用全称斜体，11 位以上作者截断为前 10 位 + et al.。",
      "Smith, J.A., Jones, B. and Wang, C. (2020) Article title here. New Phytologist 225: 123–130."),
    J("molecular-plant", "Molecular Plant", "分子植物", "SCI 一区（中科院 2025）",
      "Molecular Plant", "Mol. Plant",
      dict(S["cell"], min_count=11, max_count=10), cell_press(),
      "Cell Press 风格：年后句点，刊名缩写斜体，卷, 页（逗号），11 位以上作者截断为前 10 位。",
      "Smith, J.A., Jones, B., and Wang, C. (2020). Article title here. Mol. Plant 13, 123–130."),
    J("the-plant-journal", "The Plant Journal", "植物杂志", "SCI 一区（中科院 2025）",
      "The Plant Journal", "Plant J.",
      dict(S["wiley3"], min_count=10, max_count=3, no_et_al_below=0), wiley(),
      "Wiley 风格：10 位以上作者截断为前 3 位 + et al.。",
      "Smith, J.A., Jones, B. and Wang, C. (2020) Article title here. Plant J. 101: 123–130."),
    J("plant-biotechnology-journal", "Plant Biotechnology Journal", "植物生物技术杂志", "SCI 一区（中科院 2025）",
      "Plant Biotechnology Journal", "Plant Biotechnol. J.",
      dict(S["wiley"], min_count=8, max_count=6, no_et_al_below=0), wiley(),
      "Wiley 风格：8 位以上作者截断为前 6 位 + et al.。",
      "Smith, J.A., Jones, B. and Wang, C. (2020) Article title here. Plant Biotechnol. J. 18: 123–130."),
    J("plant-cell-and-environment", "Plant, Cell & Environment", "植物、细胞与环境", "SCI 一区（中科院 2025）",
      "Plant, Cell & Environment", "Plant Cell Environ.",
      dict(S["wiley_amp2"], min_count=8, max_count=6, no_et_al_below=0, use_last=True), wiley(),
      "Wiley 风格：末位作者用 & 连接；8 位以上列前 6 位 + … + 末位作者（样例句为 3 作者情形）。",
      "Smith, J.A., Jones, B. & Wang, C. (2020) Article title here. Plant Cell Environ. 43: 123-130."),
    J("nature-plants", "Nature Plants", "自然·植物", "SCI 一区（中科院 2025）",
      "Nature Plants", "Nat. Plants", "nature", nature(),
      "Nature 风格：年份放在最后括号内，卷后用逗号。",
      "Smith, J. A., Jones, B. & Wang, C. Article title here. Nat. Plants 6, 123–130 (2020)."),
    J("trends-in-plant-science", "Trends in Plant Science", "植物科学趋势", "SCI 一区（中科院 2025）",
      "Trends in Plant Science", "Trends Plant Sci.", "cell", cell_press(),
      "Cell Press 风格，与 Molecular Plant 相同。",
      "Smith, J.A., Jones, B., and Wang, C. (2020). Article title here. Trends Plant Sci. 25, 123–130."),
    J("plant-communications", "Plant Communications", "植物通讯", "SCI 一区（中科院 2025）",
      "Plant Communications", "Plant Commun.", "cell", cell_press(),
      "Cell Press 风格。",
      "Smith, J.A., Jones, B., and Wang, C. (2020). Article title here. Plant Commun. 1, 100–110."),
    J("journal-of-integrative-plant-biology", "Journal of Integrative Plant Biology", "整合植物生物学杂志（JIPB）", "SCI 一区（中科院 2025）",
      "Journal of Integrative Plant Biology", "J. Integr. Plant Biol.", "wiley", wiley(),
      "Wiley 风格，刊名缩写带句点。",
      "Smith, J.A., Jones, B. and Wang, C. (2020) Article title here. J. Integr. Plant Biol. 62: 123–130."),
    J("science-china-life-sciences", "Science China Life Sciences", "中国科学：生命科学", "SCI 一区（中科院 2025）",
      "Science China Life Sciences", "Sci. China Life Sci.", "springer", springer(),
      "Springer 风格：作者逗号分隔，刊名缩写无点。",
      "Smith, J.A., Jones, B., Wang, C. (2020) Article title here. Sci China Life Sci 63: 123–130."),
    J("annual-review-of-plant-biology", "Annual Review of Plant Biology", "植物生物学年度评论", "SCI 一区（中科院 2025）",
      "Annual Review of Plant Biology", "Annu. Rev. Plant Biol.",
      dict(S["springer"], max_count=0, no_et_al_below=0), annual_reviews(),
      "Annual Reviews 风格：作者全列，刊名缩写斜体。",
      "Smith, J.A., Jones, B., Wang, C. (2020) Article title here. Annu. Rev. Plant Biol. 71: 1–30."),
    J("plant-phenomics", "Plant Phenomics", "植物表型组学", "SCI 一区（中科院 2025）",
      "Plant Phenomics", "Plant Phenomics", "aspb",
      [
          T("authors"),
          T("year", lead=" ", prefix="(", suffix=")"),
          T("title", lead=" "),
          T("journal", lead=". ", italic=True),
          T("volume_or_year", lead=" "),
          T("pages", lead=": "),
          T("text", text="."),
      ],
      "Science Partner Journal 风格：刊名全称，卷号位置用年份，卷: 文章号。",
      "Smith JA, Jones B, Wang C (2020) Article title here. Plant Phenomics 2020: 123."),
    J("horticultural-plant-journal", "Horticultural Plant Journal", "园艺植物学报", "SCI 一区（中科院 2025）",
      "Horticultural Plant Journal", "Hortic. Plant J.", "elsevier", elsevier(),
      "Elsevier/KeAi 风格：作者姓+名缩写无点。",
      "Smith JA, Jones B, Wang C (2020) Article title here. Hortic Plant J 6: 123–130."),
    J("the-crop-journal", "The Crop Journal", "作物学报（英文版）", "SCI 一区（中科院 2025）",
      "The Crop Journal", "Crop J.", "elsevier", elsevier(),
      "Elsevier/KeAi 风格。",
      "Smith JA, Jones B, Wang C (2020) Article title here. Crop J 8: 123–130."),
    J("theoretical-and-applied-genetics", "Theoretical and Applied Genetics", "理论与应用遗传学", "SCI 一区（中科院 2025）",
      "Theoretical and Applied Genetics", "Theor. Appl. Genet.", "springer", springer(),
      "Springer 风格。",
      "Smith, J.A., Jones, B., Wang, C. (2020) Article title here. Theor Appl Genet 133: 123–130."),
    J("rice", "Rice", "稻（Rice）", "SCI 一区（中科院 2025）",
      "Rice", "Rice", "springer", springer(),
      "Springer 风格，电子刊常用文章号代替页码。",
      "Smith, J.A., Jones, B., Wang, C. (2020) Article title here. Rice 13: 89."),
    J("journal-of-integrative-agriculture", "Journal of Integrative Agriculture", "农业集成学报", "SCI 一区（中科院 2025）",
      "Journal of Integrative Agriculture", "J. Integr. Agric.", "elsevier", elsevier(),
      "Elsevier 风格。",
      "Smith JA, Jones B, Wang C (2020) Article title here. J Integr Agric 19: 123–130."),
    J("field-crops-research", "Field Crops Research", "大田作物研究", "SCI 一区（中科院 2025）",
      "Field Crops Research", "Field Crops Res.", "elsevier", elsevier(),
      "Elsevier 风格。",
      "Smith JA, Jones B, Wang C (2020) Article title here. Field Crops Res 250: 107–120."),
    J("pest-management-science", "Pest Management Science", "害虫管理科学", "SCI 一区（中科院 2025）",
      "Pest Management Science", "Pest Manag. Sci.", "wiley", wiley(),
      "Wiley 风格。",
      "Smith, J.A., Jones, B. and Wang, C. (2020) Article title here. Pest Manag. Sci. 76: 123–130."),
    J("postharvest-biology-and-technology", "Postharvest Biology and Technology", "采后生物学与技术", "SCI 一区（中科院 2025）",
      "Postharvest Biology and Technology", "Postharvest Biol. Technol.", "elsevier", elsevier(),
      "Elsevier 风格。",
      "Smith JA, Jones B, Wang C (2020) Article title here. Postharvest Biol Technol 170: 111–320."),
    J("agriculture-ecosystems-and-environment", "Agriculture, Ecosystems & Environment", "农业、生态系统与环境", "SCI 一区（中科院 2025）",
      "Agriculture, Ecosystems & Environment", "Agric. Ecosyst. Environ.", "elsevier", elsevier(),
      "Elsevier 风格。",
      "Smith JA, Jones B, Wang C (2020) Article title here. Agric Ecosyst Environ 300: 107–000."),

    J("plant-diversity", "Plant Diversity", "植物多样性", "SCI 一区（中科院 2025）",
      "Plant Diversity", "Plant Divers.", "elsevier", elsevier(),
      "Elsevier/KeAi 风格：作者姓+名缩写无点，年份括号，卷: 页。",
      "Smith JA, Jones B, Wang C (2020) Article title here. Plant Divers 45: 123–130."),

    # ================= SCI 二区（中科院 2025·精选） =================
    J("journal-of-experimental-botany", "Journal of Experimental Botany", "实验植物学杂志", "SCI 二区（中科院 2025）",
      "Journal of Experimental Botany", "J. Exp. Bot.",
      dict(S["oup"], min_count=11, max_count=3, no_et_al_below=0),
      [
          T("authors"),
          T("year", lead=" ", prefix="(", suffix=")"),
          T("title", lead=" "),
          T("journal_abbr", lead=". ", italic=True),
          T("volume", lead=" "),
          T("pages", lead=", "),
          T("text", text="."),
      ],
      "Oxford 风格：刊名缩写带句点，卷后用逗号；11 位以上作者截断为前 3 位 + et al.。",
      "Smith, J.A., Jones, B. and Wang, C. (2020) Article title here. J. Exp. Bot. 71, 123–130."),
    J("annals-of-botany", "Annals of Botany", "植物学年鉴", "SCI 二区（中科院 2025）",
      "Annals of Botany", "Ann. Bot.",
      dict(S["oup"], min_count=7, max_count=3, no_et_al_below=0),
      [
          T("authors"),
          T("year", lead=". "),
          T("title", lead=". "),
          T("journal", lead=". ", italic=True),
          T("volume", lead=" "),
          T("pages", lead=": "),
          T("text", text="."),
      ],
      "Oxford 风格：年份无括号且后接句点，刊名全称斜体，卷: 页；7 位以上作者截断为前 3 位。",
      "Smith, J.A., Jones, B. and Wang, C. 2020. Article title here. Annals of Botany 125: 123–130."),
    J("plant-science", "Plant Science", "植物科学", "SCI 二区（中科院 2025）",
      "Plant Science", "Plant Sci.", "elsevier", elsevier(),
      "Elsevier 风格。",
      "Smith JA, Jones B, Wang C (2020) Article title here. Plant Sci 300: 110–000."),
    J("frontiers-in-plant-science", "Frontiers in Plant Science", "植物科学前沿", "SCI 二区（中科院 2025）",
      "Frontiers in Plant Science", "Front. Plant Sci.", "frontiers",
      [
          T("authors"),
          T("year", lead=" ", prefix="(", suffix=")"),
          T("title", lead=" "),
          T("journal_abbr", lead=". ", italic=True),
          T("volume", lead=" "),
          T("pages", lead=": "),
          T("text", text="."),
      ],
      "Frontiers 风格：名缩写带点带空格，刊名缩写保留句点，卷: 文章号。",
      "Smith, J. A., Jones, B. and Wang, C. (2020) Article title here. Front. Plant Sci. 11: 1234."),
    J("bmc-plant-biology", "BMC Plant Biology", "BMC 植物生物学", "SCI 二区（中科院 2025）",
      "BMC Plant Biology", "BMC Plant Biol.", "elsevier", vancouver(),
      "BMC/Vancouver 风格：作者姓+名缩写，年份;卷:文章号。",
      "Smith JA, Jones B, Wang C. Article title here. BMC Plant Biol. 2020;20:123."),
    J("plant-cell-reports", "Plant Cell Reports", "植物细胞报告", "SCI 二区（中科院 2025）",
      "Plant Cell Reports", "Plant Cell Rep.", "springer", springer(),
      "Springer 风格。",
      "Smith, J.A., Jones, B., Wang, C. (2020) Article title here. Plant Cell Rep 39: 123–130."),
    J("environmental-and-experimental-botany", "Environmental and Experimental Botany", "环境与实验植物学", "SCI 二区（中科院 2025）",
      "Environmental and Experimental Botany", "Environ. Exp. Bot.", "elsevier", elsevier(),
      "Elsevier 风格。",
      "Smith JA, Jones B, Wang C (2020) Article title here. Environ Exp Bot 170: 103–000."),
    J("journal-of-plant-physiology", "Journal of Plant Physiology", "植物生理学杂志", "SCI 二区（中科院 2025）",
      "Journal of Plant Physiology", "J. Plant Physiol.", "elsevier", elsevier(),
      "Elsevier 风格。",
      "Smith JA, Jones B, Wang C (2020) Article title here. J Plant Physiol 250: 153–000."),

    # ================= 中文核心 =================
    J("cn-hereditas", "遗传（Hereditas）", "遗传", "中文核心（植物类）",
      "遗传", "Hereditas", "gbt", gbt_cn(),
      "GB/T 7714 顺序编码制：中文作者全名，英文作者姓全大写+名缩写，题名[J]，年, 卷(期): 页。",
      "张三, 李四, 王五. 水稻耐盐基因研究进展[J]. 遗传, 2020, 42(3): 123-130."),
    J("cn-acta-agronomica", "作物学报", "作物学报", "中文核心（植物类）",
      "作物学报", "Acta Agron. Sin.", "gbt", gbt_cn(),
      "GB/T 7714 顺序编码制，与遗传基本一致。",
      "张三, 李四, 王五. 水稻耐盐性QTL定位[J]. 作物学报, 2020, 46(3): 123-130."),
    J("cn-plant-genetic-resources", "植物遗传资源学报", "植物遗传资源学报", "中文核心（植物类）",
      "植物遗传资源学报", "J. Plant Genet. Resour.", "gbt", gbt_cn(),
      "GB/T 7714 顺序编码制。",
      "张三, 李四, 王五. 水稻种质资源耐盐性评价[J]. 植物遗传资源学报, 2020, 21(3): 123-130."),
    J("cn-biotechnol-bull", "生物技术通报", "生物技术通报", "中文核心（植物类）",
      "生物技术通报", "Biotechnol. Bull.", "gbt", gbt_cn(),
      "GB/T 7714 顺序编码制。",
      "张三, 李四, 王五. OsNHX1基因克隆与耐盐性分析[J]. 生物技术通报, 2020, 36(3): 123-130."),
    J("cn-scientia-agricultura", "中国农业科学", "中国农业科学", "中文核心（植物类）",
      "中国农业科学", "Sci. Agric. Sin.", "gbt", gbt_cn(),
      "GB/T 7714 顺序编码制。",
      "张三, 李四, 王五. 水稻耐盐机制研究[J]. 中国农业科学, 2020, 53(3): 123-130."),
    J("cn-bulletin-botany", "植物学报", "植物学报", "中文核心（植物类）",
      "植物学报", "Chin. Bull. Bot.", "gbt", gbt_cn(),
      "GB/T 7714 顺序编码制。",
      "张三, 李四, 王五. 水稻耐盐基因功能研究[J]. 植物学报, 2020, 55(3): 123-130."),
    J("cn-molecular-plant-breeding", "分子植物育种", "分子植物育种", "中文核心（植物类）",
      "分子植物育种", "Mol. Plant Breed.", "gbt", gbt_cn(),
      "GB/T 7714 顺序编码制。",
      "张三, 李四, 王五. 水稻耐盐相关基因挖掘[J]. 分子植物育种, 2020, 18(3): 123-130."),
    J("cn-rice-science", "中国水稻科学", "中国水稻科学", "中文核心（植物类）",
      "中国水稻科学", "Chin. J. Rice Sci.", "gbt", gbt_cn(),
      "GB/T 7714 顺序编码制。",
      "张三, 李四, 王五. 水稻萌发期耐盐性评价[J]. 中国水稻科学, 2020, 34(3): 123-130."),
    J("cn-journal-of-agricultural-biotechnology", "农业生物技术学报", "农业生物技术学报", "中文核心（植物类）",
      "农业生物技术学报", "J. Agric. Biotechnol.", "gbt", gbt_cn(),
      "GB/T 7714 顺序编码制。",
      "张三, 李四, 王五. 水稻耐盐基因克隆[J]. 农业生物技术学报, 2020, 28(3): 123-130."),
    J("cn-plant-physiology-journal", "植物生理学报", "植物生理学报", "中文核心（植物类）",
      "植物生理学报", "Plant Physiol. J.", "gbt", gbt_cn(),
      "GB/T 7714 顺序编码制。",
      "张三, 李四, 王五. 水稻盐胁迫响应机制[J]. 植物生理学报, 2020, 56(3): 123-130."),
    J("cn-acta-horticulturae", "园艺学报", "园艺学报", "中文核心（植物类）",
      "园艺学报", "Acta Hortic. Sin.", "gbt", gbt_cn(),
      "GB/T 7714 顺序编码制。",
      "张三, 李四, 王五. 番茄耐盐性研究[J]. 园艺学报, 2020, 47(3): 123-130."),

    # ================= 通用格式 =================
    J("gbt7714", "GB/T 7714-2015（通用）", "国标顺序编码制", "通用格式",
      "", "", "gbt", gbt_cn(),
      "国标顺序编码制，中文期刊与国内学位论文通用。",
      "张三, 李四, 王五. 题名[J]. 刊名, 2020, 42(3): 123-130."),
    J("apa", "APA 7th", "美国心理学会格式", "通用格式",
      "", "", dict(name_order="family_first", initial_dot="dot_space", sep=", ",
                   last_sep=", & ", oxford_comma=True, max_count=20,
                   et_al="et al.", no_et_al_below=21),
      [
          T("authors"),
          T("year", lead=" ", prefix="(", suffix=")"),
          T("title", lead=". "),
          T("journal", lead=". ", italic=True),
          T("volume", lead=", ", italic=True),
          T("issue", lead="", prefix="(", suffix=")"),
          T("pages", lead=", "),
          T("doi_url", lead=". "),
      ],
      "APA 7：年份括号，刊名与卷号斜体，期号括号，DOI 链接。",
      "Smith, J. A., Jones, B., & Wang, C. (2020). Article title here. Plant Physiology, 182(3), 123–130. https://doi.org/10.1104/pp.20.00001"),
    J("vancouver", "Vancouver（医学/生物通用）", "温哥华格式", "通用格式",
      "", "", dict(name_order="family_first", initial_dot="none", sep=", ",
                   max_count=6, et_al="et al.", no_et_al_below=7),
      [
          T("authors"),
          T("title", lead=". "),
          T("journal_abbr", lead=". ", italic=True),
          T("year", lead=". "),
          T("volume", lead=";"),
          T("issue", prefix="(", suffix=")"),
          T("pages", lead=":"),
          T("text", text="."),
      ],
      "Vancouver：作者最多列 6 位，刊名缩写，年;卷(期):页。",
      "Smith JA, Jones B, Wang C. Article title here. Plant Physiol. 2020;182(3):123-130."),
    J("harvard", "Harvard（作者-年制）", "哈佛格式", "通用格式",
      "", "", dict(name_order="family_first", initial_dot="none", sep=", ",
                   last_sep=" and ", max_count=3, et_al="et al.", no_et_al_below=4),
      [
          T("authors"),
          T("year", lead=" ", prefix="(", suffix=")"),
          T("title", lead=" "),
          T("journal", lead=". ", italic=True),
          T("volume", lead=" "),
          T("pages", lead=", "),
          T("text", text="."),
      ],
      "Harvard：作者-年制，正文引用 (Smith et al., 2020)。",
      "Smith JA, Jones B and Wang C (2020) Article title here. Plant Physiology 182, 123–130."),
    J("nature-generic", "Nature（通用）", "自然格式", "通用格式",
      "", "", "nature", nature(),
      "Nature 系列通用格式。",
      "Smith, J. A., Jones, B. & Wang, C. Article title here. Nature 580, 123–130 (2020)."),
    J("science-generic", "Science（通用）", "科学格式", "通用格式",
      "", "", dict(name_order="given_first", initial_dot="dot_space", sep=", ",
                   last_sep=", and "),
      [
          T("authors"),
          T("title", lead=", "),
          T("journal_abbr", lead=". ", italic=True),
          T("volume", lead=" "),
          T("pages", lead=", "),
          T("year", lead=" ", prefix="(", suffix=")"),
          T("text", text="."),
      ],
      "Science：名在前姓在后，年份末尾括号。",
      "J. A. Smith, B. Jones, and C. Wang, Article title here. Plant Physiol. 182, 123–130 (2020)."),
]


def main():
    # 中文期刊与国标格式不使用刊名斜体
    for item in ITEMS:
        if item["id"].startswith("cn-") or item["id"] == "gbt7714":
            item["options"]["italic_journal"] = False
        item["sample"] = item["sample"].replace("\u2013", "-")
    data = {"version": 1, "templates": ITEMS}
    path = os.path.join(ROOT, "data", "templates.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print(f"写入 {path}，共 {len(ITEMS)} 个模板")


if __name__ == "__main__":
    main()

