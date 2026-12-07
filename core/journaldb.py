"""期刊库：ISO-4 缩写、中文刊名、学科分组。"""
from __future__ import annotations

import re

# ISO-4 / LTWA 常用词缩写表（植物、农学、生物学、通用科学）
LTWA: dict[str, str] = {
    "journal": "J.", "science": "Sci.", "sciences": "Sci.", "scientific": "Sci.",
    "plant": "Plant", "plants": "Plants", "physiology": "Physiol.",
    "physiological": "Physiol.", "biology": "Biol.", "biological": "Biol.",
    "molecular": "Mol.", "cell": "Cell", "cells": "Cell", "cellular": "Cell.",
    "biotechnology": "Biotechnol.", "biochemical": "Biochem.",
    "biochemistry": "Biochem.", "genetics": "Genet.", "genomic": "Genom.",
    "genomics": "Genom.", "genome": "Genome", "ecology": "Ecol.",
    "ecological": "Ecol.", "evolution": "Evol.", "evolutionary": "Evol.",
    "botany": "Bot.", "botanical": "Bot.", "agriculture": "Agric.",
    "agricultural": "Agric.", "agronomy": "Agron.", "agronomic": "Agron.",
    "crop": "Crop", "crops": "Crops", "research": "Res.", "review": "Rev.",
    "reviews": "Rev.", "letters": "Lett.", "bulletin": "Bull.",
    "international": "Int.", "national": "Natl.", "american": "Am.",
    "european": "Eur.", "chinese": "Chin.", "nature": "Nat.", "natural": "Nat.",
    "advances": "Adv.", "progress": "Prog.", "current": "Curr.",
    "opinion": "Opin.", "trends": "Trends", "annual": "Annu.",
    "proceedings": "Proc.", "academy": "Acad.", "society": "Soc.",
    "methods": "Methods", "protocols": "Protoc.", "technology": "Technol.",
    "technological": "Technol.", "environment": "Environ.",
    "environmental": "Environ.", "experimental": "Exp.", "forest": "For.",
    "forestry": "For.", "horticulture": "Hortic.", "horticultural": "Hortic.",
    "postharvest": "Postharvest", "management": "Manag.",
    "pathology": "Pathol.", "pathological": "Pathol.", "disease": "Dis.",
    "breeding": "Breed.", "improvement": "Improv.", "production": "Prod.",
    "quality": "Qual.", "safety": "Saf.", "food": "Food", "chemistry": "Chem.",
    "chemical": "Chem.", "physics": "Phys.", "biophysics": "Biophys.",
    "structural": "Struct.", "systems": "Syst.", "resources": "Resour.",
    "diversity": "Divers.", "conservation": "Conserv.", "global": "Glob.",
    "climate": "Clim.", "water": "Water", "soil": "Soil", "nutrient": "Nutr.",
    "nutrition": "Nutr.", "photosynthesis": "Photosynth.", "stress": "Stress",
    "tolerance": "Tolerance", "resistance": "Resist.", "development": "Dev.",
    "developmental": "Dev.", "growth": "Growth", "regulation": "Regul.",
    "signal": "Signal", "signaling": "Signal.", "transduction": "Transduct.",
    "expression": "Expr.", "functional": "Funct.", "integrative": "Integr.",
    "applied": "Appl.", "basic": "Basic", "general": "Gen.",
    "frontiers": "Front.", "microbiology": "Microbiol.", "microbial": "Microb.",
    "virology": "Virol.", "mycology": "Mycol.", "fungal": "Fungal",
    "grassland": "Grassl.", "industry": "Ind.", "industrial": "Ind.",
    "products": "Prod.", "processing": "Process.", "storage": "Storage",
    "seed": "Seed", "seeds": "Seeds", "root": "Root", "roots": "Roots",
    "leaf": "Leaf", "leaves": "Leaves", "flower": "Flower", "flowering": "Flower.",
    "fruit": "Fruit", "tree": "Tree", "trees": "Trees", "grass": "Grass",
    "rice": "Rice", "wheat": "Wheat", "maize": "Maize", "cotton": "Cotton",
    "soybean": "Soybean", "barley": "Barley", "cereal": "Cereal",
    "cereals": "Cereals", "oil": "Oil", "seed": "Seed", "plant": "Plant",
    "model": "Model", "mechanism": "Mech.", "mechanisms": "Mech.",
    "interaction": "Interact.", "interactions": "Interact.",
    "responses": "Respons.", "response": "Respons.", "adaptation": "Adapt.",
    "physiologia": "Physiol.", "plantarum": "Plant.",
    "biologia": "Biol.", "plant": "Plant", "acta": "Acta",
    "scientia": "Sci.", "sinica": "Sin.", "agriculturae": "Agric.",
    "borealis": "Bor.", "australis": "Aust.", "japonica": "Jpn.",
    "biologica": "Biol.", "experimentalis": "Exp.",
}

STOPWORDS = {"of", "and", "the", "in", "on", "for", "with", "&", "a", "an", "to", "at", "by"}

# 官方/惯用缩写（优先于算法）
KNOWN_ABBR: dict[str, str] = {
    "the plant cell": "Plant Cell",
    "plant cell": "Plant Cell",
    "the plant journal": "Plant J.",
    "plant journal": "Plant J.",
    "molecular plant": "Mol. Plant",
    "nature plants": "Nat. Plants",
    "nature genetics": "Nat. Genet.",
    "nature biotechnology": "Nat. Biotechnol.",
    "nature": "Nature",
    "science": "Science",
    "cell": "Cell",
    "trends in plant science": "Trends Plant Sci.",
    "journal of integrative plant biology": "J. Integr. Plant Biol.",
    "new phytologist": "New Phytol.",
    "plant physiology": "Plant Physiol.",
    "plant biotechnology journal": "Plant Biotechnol. J.",
    "plant communications": "Plant Commun.",
    "molecular plant pathology": "Mol. Plant Pathol.",
    "plant, cell & environment": "Plant Cell Environ.",
    "plant cell & environment": "Plant Cell Environ.",
    "plant cell and environment": "Plant Cell Environ.",
    "plant diversity": "Plant Divers.",
    "science china life sciences": "Sci. China Life Sci.",
    "science china-life sciences": "Sci. China Life Sci.",
    "annual review of plant biology": "Annu. Rev. Plant Biol.",
    "plant phenomics": "Plant Phenomics",
    "horticultural plant journal": "Hortic. Plant J.",
    "the crop journal": "Crop J.",
    "crop journal": "Crop J.",
    "theoretical and applied genetics": "Theor. Appl. Genet.",
    "rice": "Rice",
    "journal of integrative agriculture": "J. Integr. Agric.",
    "field crops research": "Field Crops Res.",
    "pest management science": "Pest Manag. Sci.",
    "postharvest biology and technology": "Postharvest Biol. Technol.",
    "agriculture, ecosystems & environment": "Agric. Ecosyst. Environ.",
    "agriculture ecosystems & environment": "Agric. Ecosyst. Environ.",
    "agriculture ecosystems and environment": "Agric. Ecosyst. Environ.",
    "journal of experimental botany": "J. Exp. Bot.",
    "annals of botany": "Ann. Bot.",
    "planta": "Planta",
    "plant science": "Plant Sci.",
    "frontiers in plant science": "Front. Plant Sci.",
    "frontiers in genetics": "Front. Genet.",
    "bmc plant biology": "BMC Plant Biol.",
    "plant molecular biology": "Plant Mol. Biol.",
    "plant cell reports": "Plant Cell Rep.",
    "physiologia plantarum": "Physiol. Plant.",
    "environmental and experimental botany": "Environ. Exp. Bot.",
    "journal of plant physiology": "J. Plant Physiol.",
    "plant growth regulation": "Plant Growth Regul.",
    "molecular breeding": "Mol. Breed.",
    "euphytica": "Euphytica",
    "plant and soil": "Plant Soil",
    "journal of agricultural and food chemistry": "J. Agric. Food Chem.",
    "food chemistry": "Food Chem.",
    "proceedings of the national academy of sciences of the united states of america": "Proc. Natl. Acad. Sci. U. S. A.",
    "proceedings of the national academy of sciences": "Proc. Natl. Acad. Sci. U. S. A.",
    "nucleic acids research": "Nucleic Acids Res.",
    "bioinformatics": "Bioinformatics",
    "plant methods": "Plant Methods",
    "the plant genome": "Plant Genome",
    "plant genome": "Plant Genome",
    "molecular ecology": "Mol. Ecol.",
    "molecular ecology resources": "Mol. Ecol. Resour.",
    "ecology letters": "Ecol. Lett.",
    "journal of ecology": "J. Ecol.",
    "tree physiology": "Tree Physiol.",
    "annals of forest science": "Ann. For. Sci.",
    "journal of systematics and evolution": "J. Syst. Evol.",
    "journal of plant ecology": "J. Plant Ecol.",
    "grassland research": "Grassl. Res.",
    "molecular plant-microbe interactions": "Mol. Plant-Microbe Interact.",
    "plant physiology and biochemistry": "Plant Physiol. Biochem.",
    "journal of integrative plant biology": "J. Integr. Plant Biol.",
    "genomics, proteomics & bioinformatics": "Genomics Proteomics Bioinformatics",
    "biotechnology bulletin": "Biotechnol. Bull.",
    "hereditas": "Hereditas",
    # --- 常见跨学科 / 综合刊 ---
    "scientific reports": "Sci. Rep.",
    "nature communications": "Nat. Commun.",
    "nature food": "Nat. Food",
    "nature reviews molecular cell biology": "Nat. Rev. Mol. Cell Biol.",
    "nature reviews genetics": "Nat. Rev. Genet.",
    "nature reviews microbiology": "Nat. Rev. Microbiol.",
    "genome biology": "Genome Biol.",
    "gigascience": "GigaScience",
    "elife": "eLife",
    "plos one": "PLoS ONE",
    "plos genetics": "PLoS Genet.",
    "plos biology": "PLoS Biol.",
    "bmc genomics": "BMC Genomics",
    "bmc biology": "BMC Biol.",
    "cells": "Cells",
    "agronomy": "Agronomy",
    "agriculture": "Agriculture",
    "agronomy for sustainable development": "Agron. Sustain. Dev.",
    "science of the total environment": "Sci. Total Environ.",
    "plant physiology and biochemistry": "Plant Physiol. Biochem.",
    "journal of plant growth regulation": "J. Plant Growth Regul.",
    "annual review of genetics": "Annu. Rev. Genet.",
    "trends in genetics": "Trends Genet.",
    "trends in biotechnology": "Trends Biotechnol.",
    "current opinion in plant biology": "Curr. Opin. Plant Biol.",
    "current opinion in biotechnology": "Curr. Opin. Biotechnol.",
    "plant direct": "Plant Direct",
    "plant signaling & behavior": "Plant Signal. Behav.",
    "plant signaling and behavior": "Plant Signal. Behav.",
    "plant molecular biology reporter": "Plant Mol. Biol. Report.",
    "plant soil": "Plant Soil",
    "journal of plant nutrition": "J. Plant Nutr.",
    "journal of plant nutrition and fertilizers": "J. Plant Nutr. Fert.",
    "journal of agricultural science": "J. Agric. Sci.",
    "journal of the science of food and agriculture": "J. Sci. Food Agric.",
    "journal of cereal science": "J. Cereal Sci.",
    "crop protection": "Crop Prot.",
    "crop science": "Crop Sci.",
    "journal of agronomy and crop science": "J. Agron. Crop Sci.",
    "agricultural water management": "Agric. Water Manag.",
    "soil and tillage research": "Soil Tillage Res.",
    "pest management science": "Pest Manag. Sci.",
    "journal of pest science": "J. Pest Sci.",
    "insect science": "Insect Sci.",
    "horticulture research": "Hortic. Res.",
    "scientia horticulturae": "Sci. Hortic.",
    "rice science": "Rice Sci.",
    "journal of bioresources and bioproducts": "J. Bioresour. Bioprod.",
    "industrial crops and products": "Ind. Crops Prod.",
    "biomass and bioenergy": "Biomass Bioenergy",
    "bioenergy research": "Bioenergy Res.",
}

# 中文期刊
CN_JOURNALS: dict[str, dict[str, str]] = {
    "遗传": {"en": "Hereditas (Beijing)", "abbr": "Hereditas", "issn": "0253-9772"},
    "作物学报": {"en": "Acta Agronomica Sinica", "abbr": "Acta Agron. Sin.", "issn": "0496-3490"},
    "植物遗传资源学报": {"en": "Journal of Plant Genetic Resources", "abbr": "J. Plant Genet. Resour.", "issn": "1672-1810"},
    "生物技术通报": {"en": "Biotechnology Bulletin", "abbr": "Biotechnol. Bull.", "issn": "1002-5464"},
    "中国农业科学": {"en": "Scientia Agricultura Sinica", "abbr": "Sci. Agric. Sin.", "issn": "0578-1752"},
    "植物学报": {"en": "Chinese Bulletin of Botany", "abbr": "Chin. Bull. Bot.", "issn": "1674-3466"},
    "分子植物育种": {"en": "Molecular Plant Breeding", "abbr": "Mol. Plant Breed.", "issn": "1672-416X"},
    "中国水稻科学": {"en": "Chinese Journal of Rice Science", "abbr": "Chin. J. Rice Sci.", "issn": "1001-7216"},
    "农业生物技术学报": {"en": "Journal of Agricultural Biotechnology", "abbr": "J. Agric. Biotechnol.", "issn": "1674-7968"},
    "植物生理学报": {"en": "Plant Physiology Journal", "abbr": "Plant Physiol. J.", "issn": "2095-1108"},
    "园艺学报": {"en": "Acta Horticulturae Sinica", "abbr": "Acta Hortic. Sin.", "issn": "0513-353X"},
    "中国农业科技导报": {"en": "Journal of Agricultural Science and Technology", "abbr": "J. Agric. Sci. Technol.", "issn": "1008-0864"},
    "植物营养与肥料学报": {"en": "Journal of Plant Nutrition and Fertilizers", "abbr": "J. Plant Nutr. Fert.", "issn": "1008-505X"},
    "应用生态学报": {"en": "Chinese Journal of Applied Ecology", "abbr": "Chin. J. Appl. Ecol.", "issn": "1001-9332"},
    "生态学报": {"en": "Acta Ecologica Sinica", "abbr": "Acta Ecol. Sin.", "issn": "1000-0933"},
    "中国生物化学与分子生物学报": {"en": "Chinese Journal of Biochemistry and Molecular Biology", "abbr": "Chin. J. Biochem. Mol. Biol.", "issn": "1007-7626"},
    "生物工程学报": {"en": "Chinese Journal of Biotechnology", "abbr": "Chin. J. Biotechnol.", "issn": "1000-3061"},
    "植物保护学报": {"en": "Journal of Plant Protection", "abbr": "J. Plant Prot.", "issn": "0577-7518"},
    "作物杂志": {"en": "Crops", "abbr": "Crops", "issn": "1001-7283"},
    "中国农学通报": {"en": "Chinese Agricultural Science Bulletin", "abbr": "Chin. Agric. Sci. Bull.", "issn": "1000-6850"},
}


def _norm(s: str) -> str:
    s = (s or "").strip()
    s = s.replace("\u00ad", "")
    s = re.sub(r"^\s*the\s+", "", s, flags=re.I)
    s = re.sub(r"<[^>]+>", "", s)
    s = re.sub(r"\s+", " ", s)
    return s.lower()


def _normalize_hint(hint: str) -> str:
    """把 "Nat Commun" 这类无点缩写补成 "Nat. Commun."。"""
    hint = re.sub(r"\s+", " ", hint.strip())
    words = hint.split()
    if len(words) <= 1:
        return hint
    out: list[str] = []
    for w in words:
        core = w.strip(".")
        if core.lower() in STOPWORDS:
            continue
        if w.endswith("."):
            out.append(w)
        elif len(core) <= 2:
            out.append(core)
        elif core.isupper():
            out.append(core)
        else:
            out.append(core + ".")
    res = " ".join(out)
    return res or hint


def abbreviate_journal(full: str, hint: str = "") -> str:
    """把期刊全称转成 ISO-4 风格缩写。优先用已知映射。"""
    full = (full or "").strip()
    if not full:
        return _normalize_hint(hint) if hint else ""
    key = _norm(full)
    if key in KNOWN_ABBR:
        return KNOWN_ABBR[key]
    if full in CN_JOURNALS:
        return CN_JOURNALS[full]["abbr"]
    for cn, meta in CN_JOURNALS.items():
        if meta["en"].lower() == key:
            return meta["abbr"]

    # 若 hint 看起来已经是缩写（短、含大写），规范化后使用
    hint = (hint or "").strip()
    if hint and len(hint) <= len(full) * 0.9 and re.search(r"[A-Z]", hint):
        return _normalize_hint(hint)

    words = re.split(r"[\s]+", full)
    words = [w for w in words if w]
    if len(words) == 1:
        return full          # 单词刊名一般不缩写
    out: list[str] = []
    for w in words:
        low = re.sub(r"[^A-Za-z]", "", w).lower()
        if low in STOPWORDS or not low:
            continue
        if low in LTWA:
            a = LTWA[low]
        elif len(low) <= 4:
            a = w[:1].upper() + w[1:]
        else:
            a = w[:4].rstrip("aeiou") .capitalize() + "."
            a = a[:1].upper() + a[1:]
        # 保留连字符复合词
        if "-" in w and low not in LTWA:
            a = "".join(p[:1].upper() + p[1:] for p in w.split("-")) + "."
        out.append(a if a.endswith(".") or low in LTWA else a)
    res = " ".join(out)
    res = re.sub(r"\s+", " ", res).strip()
    return res or full


def journal_meta(full: str) -> dict:
    """返回期刊的中文名/英文名/ISSN 信息（用于界面展示）。"""
    full = (full or "").strip()
    if full in CN_JOURNALS:
        d = dict(CN_JOURNALS[full])
        d["cn"] = full
        return d
    for cn, meta in CN_JOURNALS.items():
        if meta["en"].lower() == full.lower():
            d = dict(meta)
            d["cn"] = cn
            return d
    return {"cn": "", "en": full, "abbr": abbreviate_journal(full), "issn": ""}
