"""Independent semantic and lineage audit for new Fase B/C question files."""
from __future__ import annotations

import hashlib
import json
import math
import re
from collections import Counter
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MANIFEST = json.loads((ROOT / "fase_bc_production_manifest.json").read_text(encoding="utf-8"))
MAPPING = json.loads((ROOT / "fase_bc_pemetaan_km_indikator.json").read_text(encoding="utf-8"))


def keyed_value(item):
    options = item["pilihan"]
    key = item["jawaban"]
    if key not in options:
        raise ValueError("label jawaban tidak ada pada pilihan")
    return options[key]


def frac_pair(pair):
    return Fraction(int(pair[0]), int(pair[1]))


def number_words(n):
    small = ["nol", "satu", "dua", "tiga", "empat", "lima", "enam", "tujuh", "delapan", "sembilan",
             "sepuluh", "sebelas", "dua belas", "tiga belas", "empat belas", "lima belas", "enam belas",
             "tujuh belas", "delapan belas", "sembilan belas"]
    if n < 20: return small[n]
    if n < 100:
        return ("dua puluh", "tiga puluh", "empat puluh", "lima puluh", "enam puluh", "tujuh puluh", "delapan puluh", "sembilan puluh")[n // 10 - 2] + ("" if n % 10 == 0 else " " + small[n % 10])
    if n < 1000:
        h, tail = divmod(n, 100)
        return ("seratus" if h == 1 else small[h] + " ratus") + ("" if not tail else " " + number_words(tail))
    th, tail = divmod(n, 1000)
    return ("seribu" if th == 1 else number_words(th) + " ribu") + ("" if not tail else " " + number_words(tail))


def expected(phase, item):
    t, d, q = item["soal_type"], item["visual_data"], item["pertanyaan"].lower()
    if phase == "B":
        if t == "b_number_sense":
            if "batas_awal" in d:
                step = (d["batas_akhir"] - d["batas_awal"]) // d["jumlah_bagian"]
                return d["batas_awal"] + step * d["posisi_titik"]
            values = d["bilangan"]
            return max(values) if "terbesar" in q else min(values)
        if t == "b_place_value":
            if "nilai_tempat" in d: return sum(d["nilai_tempat"])
            if "nama" in d: return number_words(d["bilangan"]) if "kata-kata" in q else d["bilangan"]
            if isinstance(d.get("bilangan"),list):
                return max(d["bilangan"]) if "terbesar" in q else min(d["bilangan"])
            powers = {"ribuan": 1000, "ratusan": 100, "puluhan": 10, "satuan": 1}
            n, pos = d["bilangan"], d["posisi"]
            return n // powers[pos] % 10 * powers[pos]
        if t == "b_patterns_add_sub_100":
            if "pola_dasar" in d: return d["pola_dasar"][4 % len(d["pola_dasar"])]
            seq = d["suku"]
            return seq[-1] + seq[1] - seq[0]
        if t == "b_add_sub_1000":
            return d["a"] + d["b"] if d["operator"] == "+" else d["a"] - d["b"]
        if t == "b_mult_div_100":
            return d["a"] * d["b"] if d["operator"] == "×" else d["a"] // d["b"]
        if t == "b_money_thousands":
            if "jumlah" in q: return d["total_ribuan"] * 1000
            m = re.search(r"dibayar Rp([\d.]+)", item["pertanyaan"])
            return int(m.group(1).replace(".", "")) - d["total_ribuan"] * 1000
        if t == "b_equivalent_fractions": return f"{d['pecahan_senilai'][0]}/{d['pecahan_senilai'][1]}"
        if t == "b_fraction_compare":
            a, b = map(frac_pair, d["pecahan"])
            return "pecahan pertama" if a > b else "pecahan kedua" if a < b else "nilainya sama"
        if t == "b_decimal_sense":
            values = d["desimal"]
            return values[-1] if "terbesar" in q else values[0]
        if t == "b_tenths_hundredths_percent": return f"{d['desimal']}; {d['persen']}%"
        if t == "b_unit_conversion": return d["nilai"] * (100 if d["satuan_awal"] == "m" else 1000)
        if t == "b_area_volume":
            if "tinggi" in d: return d["panjang"] * d["lebar"] * d["tinggi"]
            return d["panjang"] * d["lebar"]
        if t == "b_compose_decompose_shapes": return sum(d["bagian"])
        if t == "b_shape_properties": return f"{d['jumlah']} {d['sifat_ditanya']}"
        if t == "b_data_present": return "piktogram" if "ikon" in q else "diagram batang"
        if t == "b_data_construct":
            return "; ".join(f"{label}: {value}" for label, value in zip(d["kategori"], d["jumlah"]))
        if t == "b_data_analyze":
            labels, values, task = d["kategori"], d["jumlah"], d.get("tugas",0)
            if task==0:return labels[values.index(max(values))]
            if task==1:return labels[values.index(min(values))]
            if task==2:return sum(values)
            return max(values)-min(values)
        if t == "b_measure_standard": return d["nilai"]
        if t == "b_multiples_factors":
            if "faktor_benar" in d: return int(keyed_value(item)) if keyed_value(item) in d["faktor_benar"] else None
            return d["bilangan"] * d["urutan_kelipatan"]
        if t == "b_unknown_add_sub_100":
            m = re.fullmatch(r"(?:(\d+) \+ □ = (\d+)|□ \+ (\d+) = (\d+)|(\d+) − □ = (\d+)|□ − (\d+) = (\d+))", d["teks_kalimat"])
            if not m: raise ValueError("persamaan tak dikenali")
            g = m.groups()
            if g[0] is not None: return int(g[1]) - int(g[0])
            if g[2] is not None: return int(g[3]) - int(g[2])
            if g[4] is not None: return int(g[4]) - int(g[5])
            return int(g[6]) + int(g[7])
    else:
        if t == "c_read_write_1000000":
            return number_words(d["bilangan"]) if isinstance(keyed_value(item), str) else d["bilangan"]
        if t == "c_place_value_1000000":
            task = d.get("tugas", "nilai_tempat")
            if task == "membandingkan": return max(d["bilangan"]) if "besar" in q else min(d["bilangan"])
            if task == "mengurutkan":
                nums = sorted(d["bilangan"], reverse=d["arah"] == "turun")
                return ", ".join(f"{n:,}".replace(",", ".") for n in nums)
            if task == "menyusun": return sum(d["bagian"])
            if task == "menguraikan": return " + ".join(map(str, d["bagian"]))
            powers = {"ratusan ribu":100000,"puluhan ribu":10000,"ribuan":1000,"ratusan":100,"puluhan":10,"satuan":1}
            p = powers[d["posisi"]]
            return d["digit"] * p
        if t == "c_money":
            total = sum(d["harga_ribuan"]) * 1000
            if "jumlah" in q: return total
            m = re.search(r"dibayar Rp([\d.]+)", item["pertanyaan"])
            return int(m.group(1).replace(".", "")) - total
        if t == "c_four_operations_100000":
            a,b,op=d["a"],d["b"],d["operator"]
            return {"+":lambda:a+b,"−":lambda:a-b,"×":lambda:a*b,"÷":lambda:a//b}[op]()
        if t == "c_multiples_factors":
            if "faktor_benar" in d: return keyed_value(item) if keyed_value(item) in d["faktor_benar"] else None
            return d["bilangan"] * d["urutan_kelipatan"]
        if t in {"c_lcm_gcf", "c_lcm_gcf_problems"}:
            nums=d.get("bilangan",d.get("interval_menit")); return math.lcm(*nums) if d.get("dicari")=="KPK" else math.gcd(*nums)
        if t == "c_fraction_compare":
            a,b=map(frac_pair,d["pecahan"]); return "pecahan pertama" if a>b else "pecahan kedua" if a<b else "nilainya sama"
        if t == "c_fraction_add_sub":
            a,b=map(frac_pair,d["pecahan"]); r=a+b if d["operator"]=="+" else a-b; return f"{r.numerator}/{r.denominator}"
        if t == "c_fraction_mult_div":
            a=d["pecahan"][0]; b=d["pecahan"][1]
            f=frac_pair(a) if isinstance(a,list) else Fraction(a,1); g=frac_pair(b) if isinstance(b,list) else Fraction(b,1)
            r=f*g if d["operator"]=="×" else f/g; return f"{r.numerator}/{r.denominator}"
        if t == "c_fraction_conversion":
            n,den=d["pecahan_asal"]; f=Fraction(n,den); rem=Fraction(n%den,den)
            mixed=(str(n//den) if rem.numerator==0 else f"{n//den} {rem.numerator}/{rem.denominator}") if n>=den else f"{n}/{den}"
            decimal=f"{float(f):.2f}".replace(".",","); return f"{mixed}; {decimal}; {int(f*100)}%"
        if t == "c_decimal_compare":
            vals=d["desimal"]; return vals[-1] if "terbesar" in q else vals[0]
        if t == "c_operation_properties": return d["sifat"]
        if t == "c_unknown_operations":
            m=re.search(r"□ ([+−×÷]) (\d+) = (\d+)",d["kalimat"])
            if not m: raise ValueError("kalimat operasi tak dikenali")
            op,b,c=m.group(1),int(m.group(2)),int(m.group(3))
            return {"+":lambda:c-b,"−":lambda:c+b,"×":lambda:c//b,"÷":lambda:c*b}[op]()
        if t in {"c_multiplicative_patterns","c_pattern_neighbors"}:
            seq,factor=d["suku"],d["faktor"]
            if d.get("arah")=="mengecil": return seq[0]*factor if "sebelum" in q else seq[-1]//factor
            return seq[0]//factor if "sebelum" in q else seq[-1]*factor
        if t in {"c_ratio_language","c_part_part_whole_ratio"}:
            a,b=d["rasio"]
            return f"{a}:{a+b}" if t=="c_part_part_whole_ratio" and "seluruh" in q else f"{a}:{b}"
        if t=="c_unit_rate": return f"{d['rasio'][0]} per 1"
        if t in {"c_ratio_word_problems","c_equivalent_ratio_table","c_proportion"}: return d["rasio"][1]*d["faktor"]
        if t=="c_perimeter_area":
            if "ukuran_bagian" in d: return sum(a*b for a,b in d["ukuran_bagian"])
            if isinstance(d.get("sisi_cm"),list): return sum(d["sisi_cm"])
            if "sisi_cm" in d: return 4*d["sisi_cm"] if d["yang_dicari"]=="keliling" else d["sisi_cm"]**2
            if d["yang_dicari"]=="keliling": return 2*(d["panjang_cm"]+d["lebar_cm"])
            return d["panjang_cm"]*d["lebar_cm"]
        if t in {"c_duration_concept","c_duration_problems"}: return d["selesai_menit"]-d["mulai_menit"] if "mulai_menit" in d else d["jam"]*60
        if t=="c_clock_reading": return f"{d['jam']:02d}.{d['menit']:02d}"
        if t=="c_time_conversion":
            q0=item["pertanyaan"].lower()
            if "windu" in q0: return d["tahun"]//8
            if "bulan" in q0: return d["bulan"]*30
            if "hari" in q0: return d["hari"]*24
            if "detik" in q0: return d["menit"]*60
            return d["jam"]*60
        if t=="c_angle_concept": return "bukaan antara dua sinar yang bertemu pada satu titik"
        if t=="c_angle_types":
            a=d["besar_sudut"]; return "lancip" if a<90 else "siku-siku" if a==90 else "tumpul"
        if t=="c_measure_angles": return d["besar_sudut"]
        if t=="c_unknown_angles": return 180-d["sudut_diketahui"]
        if t=="c_compose_decompose_3d": return d["panjang"]*d["lebar"]*d["tinggi"]
        if t=="c_spatial_views":
            v=d["tampak"]; a,b=(d["lebar"],d["kedalaman"]) if v=="atas" else (d["lebar"],d["tinggi"]) if v=="depan" else (d["kedalaman"],d["tinggi"])
            return a*b
        if t=="c_shape_characteristics": return f"{d['jumlah']} {d['sifat_ditanya']}"
        if t=="c_grid_map": return f"({d['kolom']},{d['baris']})"
        if t=="c_data_analysis":
            vals,labels,task=d["jumlah"],d["kategori"],d["tugas"]
            if task==0:return labels[vals.index(max(vals))]
            if task==1:return labels[vals.index(min(vals))]
            if task==2:return sum(vals)
            return max(vals)-min(vals)
        if t=="c_probability_scale":
            fav,total=d["hasil_menguntungkan"],d["total_hasil"]
            return "tidak mungkin" if fav==0 else "pasti" if fav==total else "kurang mungkin" if fav/total<.3 else "sangat mungkin" if fav/total>=.8 else "mungkin"
        if t=="c_probability_compare":
            i=max(range(3),key=lambda x:d["jumlah"][x]); return d["warna"][i]
        if t=="c_data_construct":
            return "; ".join(f"{label}: {value}" for label, value in zip(d["kategori"], d["jumlah"]))
        if t=="c_angle_draw": return item.get("jawaban")
    raise ValueError(f"belum ada audit kunci independen untuk {phase}/{t}")


def source_hash(item, indicator_id):
    excluded={"spesifikasi_visual","prompt_gambar","prompt_gambar_hash","prompt_aset","ilustrasi_svg","ilustrasi_svg_source_hash","status_visual"}
    source={k:v for k,v in item.items() if k not in excluded}
    payload={"item":source,"indicator_id":indicator_id,"spec_schema":"1.0","renderer":"1.3"}
    canonical=json.dumps(payload,ensure_ascii=False,sort_keys=True,separators=(",",":"))
    return hashlib.sha256(canonical.encode()).hexdigest()


def main():
    problems=[]; counts={"B":0,"C":0}; seen=set(); assessment_signatures={}
    rows = list(MANIFEST["indicators"])
    approved_indicators = {
        row["indicator_id"] for row in MANIFEST["indicators"]
        if row.get("status") == "LULUS_CLAUDE"
    }
    proposal_by_id = {
        indicator["id"]: (tp, indicator)
        for tp in MAPPING["tp_mappings"]
        for indicator in tp["proposed_indicators"]
    }
    for tracked in MANIFEST.get("hierarchy_revision", {}).get("indicators", []):
        if tracked.get("status") not in {"GENERATED_INTERNAL_AUDIT_PENDING", "LULUS_CLAUDE"}:
            continue
        proposal = proposal_by_id.get(tracked.get("indicator_id"))
        if proposal is None:
            problems.append(f"{tracked.get('indicator_id')}: tidak ditemukan dalam peta KM/indikator")
            continue
        tp, indicator = proposal
        rows.append({
            "fase": tp["fase"], "cp_id": tp["cp_id"], "atp_id": tp["atp_id"],
            "kelas": tp["kelas"], "tp_id": tp["tp_id"], "tp_rumusan": tp["tp_rumusan"],
            "km_id": indicator["km_id"], "km_rumusan": indicator["km_rumusan"],
            "indicator_id": indicator["id"], "indicator_rumusan": indicator["indikator_rumusan"],
            "soal_type": indicator["planned_generator_template"],
            "questions_expected": tracked.get("expected_questions", 40),
        })

    for row in rows:
        phase=row["fase"]; indicator=row["indicator_id"]; counts[phase]+=1
        folder=ROOT/f"soal_fase_{phase}"; path=folder/f"{indicator}.json"
        if not path.exists(): problems.append(f"{indicator}: file missing"); continue
        payload=json.loads(path.read_text(encoding="utf-8")); questions=payload.get("soal",[])
        if len(questions)!=40: problems.append(f"{indicator}: {len(questions)} soal, expected 40")
        for item in questions:
            sid=item.get("id",indicator); data=item.get("visual_data",{}); spec=item.get("spesifikasi_visual",{})
            for field,value in (("atp_id",row["atp_id"]),("tp_id",row["tp_id"]),("tp_rumusan",row["tp_rumusan"]),("km_id",row["km_id"]),("km_rumusan",row["km_rumusan"]),("indikator_rumusan",row["indicator_rumusan"]),("cp_id",row["cp_id"]),("kelas",row["kelas"]),("soal_type",row["soal_type"])):
                if item.get(field)!=value: problems.append(f"{sid}: {field} mismatch")
            if phase=="B" and row["tp_id"]=="TP-MTK-B-K3-B.2" and item.get("soal_type")=="b_place_value" and "bilangan" in data:
                raw=data["bilangan"]; numbers=raw if isinstance(raw,list) else [raw]
                if any(type(value) is not int or not 0 <= value <= 10_000 for value in numbers):
                    problems.append(f"{sid}: bilangan di luar batas TP sampai 10.000")
            if phase=="C" and item.get("soal_type")=="c_place_value_1000000":
                values=data.get("bilangan",[])
                values=values if isinstance(values,list) else [values]
                numeric=[value for value in values if type(value) is int]
                for option in item.get("pilihan",{}).values():
                    if type(option) is int: numeric.append(option)
                    elif isinstance(option,str): numeric.extend(int(raw.replace(".","")) for raw in re.findall(r"\d[\d.]*",option))
                if not numeric or any(not 0 <= value <= 1_000_000 for value in numeric):
                    problems.append(f"{sid}: bilangan/pilihan di luar batas TP sampai 1.000.000")
            if phase=="C" and item.get("soal_type")=="c_unknown_operations":
                limit_match=re.search(r"\bsampai\s+([\d.]+)",row["tp_rumusan"],re.I)
                equation=data.get("kalimat","")
                equation_match=re.fullmatch(r"\s*□\s*([+−×÷])\s*([\d.]+)\s*=\s*([\d.]+)\s*",equation)
                if limit_match and equation_match:
                    limit=int(limit_match.group(1).replace(".",""))
                    operator,raw_operand,raw_result=equation_match.groups()
                    operand,result=(int(value.replace(".","")) for value in (raw_operand,raw_result))
                    unknown={"+":result-operand,"−":result+operand,"×":result//operand if operand else -1,"÷":result*operand}[operator]
                    values=[operand,result,unknown,*item.get("pilihan",{}).values()]
                    if any(type(value) is not int or not 0 <= value <= limit for value in values):
                        problems.append(f"{sid}: bilangan/opsi kalimat operasi di luar batas TP sampai {limit}")
                elif limit_match:
                    problems.append(f"{sid}: kalimat operasi tidak dapat diuji terhadap batas TP")
            if not re.fullmatch(re.escape(indicator.replace("IDR-","SOA-",1))+r"-(DIA|PGT|PYN|CU)-(0[1-9]|10)",sid): problems.append(f"{sid}: ID pattern")
            options=item.get("pilihan",{}); key=item.get("jawaban")
            if options:
                if len(options)!=3 or len(set(map(json.dumps,options.values())))!=3 or key not in options: problems.append(f"{sid}: pilihan/kunci duplicate or invalid")
                try:
                    correct=expected(phase,item); actual=keyed_value(item)
                    if actual!=correct: problems.append(f"{sid}: key {actual!r} != independent {correct!r}")
                except Exception as exc: problems.append(f"{sid}: key audit error {type(exc).__name__}: {exc}")
            elif item.get("rubrik"):
                try:
                    correct=expected(phase,item)
                    if key!=correct: problems.append(f"{sid}: open-response answer does not match its independently reconstructed value")
                    if len(item["rubrik"])<2: problems.append(f"{sid}: open-response rubric is incomplete")
                    if item.get("soal_type")=="c_angle_draw":
                        match=re.search(r": (\d+)°", str(key))
                        angle=int(match.group(1)) if match else -1
                        kind="lancip" if angle<90 else "siku-siku" if angle==90 else "tumpul"
                        if match is None or kind!=data.get("jenis_sudut") or kind not in item.get("pertanyaan","").lower():
                            problems.append(f"{sid}: angle example does not match requested type")
                except Exception as exc: problems.append(f"{sid}: open-response audit error {type(exc).__name__}: {exc}")
            else:
                problems.append(f"{sid}: missing choices and rubric")
            prompt=item.get("prompt_gambar",""); desc=item.get("deskripsi_gambar","")
            if not desc or data.get("_deskripsi")!=desc: problems.append(f"{sid}: visual description/data mismatch")
            if hashlib.sha256(prompt.encode()).hexdigest()!=item.get("prompt_gambar_hash"): problems.append(f"{sid}: prompt hash mismatch")
            if spec.get("source_hash")!=source_hash(item,indicator): problems.append(f"{sid}: visual spec source hash mismatch")
            if spec.get("rasio")!="4:3" or spec.get("id")!=sid or spec.get("indikator_id")!=indicator: problems.append(f"{sid}: visual spec identity/ratio mismatch")
            if indicator in approved_indicators:
                if item.get("status_visual") != "DISETUJUI_CHATGPT_SITES":
                    problems.append(f"{sid}: status visual should remain approved per manifest")
                if not item.get("ilustrasi_svg"):
                    problems.append(f"{sid}: approved SVG is missing")
                if item.get("ilustrasi_svg_source_hash") != item.get("prompt_gambar_hash"):
                    problems.append(f"{sid}: approved SVG source hash mismatch")
            elif (item.get("status_visual") != "MENUNGGU_CHATGPT_SITES"
                    or item.get("ilustrasi_svg") or item.get("ilustrasi_svg_source_hash")):
                problems.append(f"{sid}: SVG status unexpectedly set")
            signature=(phase,indicator,item.get("pertanyaan"),json.dumps(data,ensure_ascii=False,sort_keys=True))
            if signature in seen: problems.append(f"{sid}: duplicate question/data")
            seen.add(signature)
            assessment=(indicator,item.get("jenis"),item.get("pertanyaan"),
                        json.dumps(options,ensure_ascii=False,separators=(",",":")))
            if assessment in assessment_signatures:
                problems.append(f"{sid}: stem/options duplicate with {assessment_signatures[assessment]}")
            else:
                assessment_signatures[assessment]=sid
    question_target = sum(row.get("questions_expected", 40) for row in rows)
    print(f"Indicators audited: B={counts['B']}, C={counts['C']}; questions expected={question_target}")
    print(f"Independent identity/key/hash/visual checks: {'PASS' if not problems else 'FAIL'}; issues={len(problems)}")
    counts_by_id=Counter(issue.split(":",1)[0].rsplit("-",2)[0] for issue in problems)
    if problems: print("Issue counts by indicator:",dict(counts_by_id))
    for issue in problems[:100]: print("-",issue)
    return 1 if problems else 0


if __name__=="__main__": raise SystemExit(main())
