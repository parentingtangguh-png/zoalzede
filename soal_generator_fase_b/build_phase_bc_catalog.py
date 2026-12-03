"""Compile the reviewed B/C TP map into isolated generator configs and manifests."""
from __future__ import annotations

import hashlib
import itertools
import json
import math
import re
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BGEN = ROOT / "soal_generator_fase_b"
CGEN = ROOT / "soal_generator_fase_c"
sys.path.insert(0, str(BGEN))
sys.path.insert(0, str(CGEN))
KINDS = ("DIA", "PGT", "PYN", "CU")
BASELINE_EXISTING_IDS = {
    "IDR-MTK-B-K3-B.1-KM01-I01", "IDR-MTK-B-K3-B.2-KM01-I01",
    "IDR-MTK-B-K3-B.3-KM01-I01", "IDR-MTK-B-K3-A.1-KM01-I01",
    "IDR-MTK-B-K3-A.2-KM01-I01",
}

C_TYPES = {
    "B.1":"c_read_write_1000000", "B.2":"c_place_value_1000000", "B.3":"c_money",
    "B.4":"c_four_operations_100000", "B.5":"c_multiples_factors", "B.6":"c_lcm_gcf",
    "B.7":"c_lcm_gcf_problems", "B.8":"c_fraction_compare", "B.9":"c_fraction_add_sub",
    "B.10":"c_fraction_mult_div", "B.11":"c_fraction_conversion", "B.12":"c_decimal_compare",
    "A.1":"c_operation_properties", "A.2":"c_unknown_operations", "A.3":"c_multiplicative_patterns",
    "A.4":"c_pattern_neighbors", "A.5":"c_ratio_language", "A.6":"c_equivalent_ratio_table",
    "A.7":"c_unit_rate", "A.8":"c_part_part_whole_ratio", "A.9":"c_ratio_word_problems",
    "A.10":"c_proportion", "P.1":"c_perimeter_area", "P.2":"c_duration_concept",
    "P.3":"c_clock_reading", "P.4":"c_time_conversion", "P.5":"c_duration_problems",
    "P.6":"c_angle_concept", "P.7":"c_angle_types", "P.8":"c_measure_angles",
    "P.9":"c_unknown_angles", "G.1":"c_compose_decompose_3d", "G.2":"c_spatial_views",
    "G.3":"c_shape_characteristics", "G.4":"c_grid_map", "D.1":"c_data_analysis",
    "D.2":"c_probability_scale", "D.3":"c_probability_compare",
}

EXTRA_B = [
    ("TP-MTK-B-K3-B.1", "KM-MTK-B-K3-B.1-02", "IDR-MTK-B-K3-B.1-KM02-I01", "b_number_sense", "compare_order",
     "Membandingkan dan memperkirakan bilangan cacah sampai 10.000 dengan acuan nilai tempat.",
     "Dari beberapa bilangan cacah sampai 10.000, murid membandingkan urutan atau memilih bilangan yang paling dekat dengan acuan ribuan."),
    ("TP-MTK-B-K3-B.2", "KM-MTK-B-K3-B.2-02", "IDR-MTK-B-K3-B.2-KM02-I01", "b_place_value", "read_write",
     "Membaca dan menulis bilangan cacah sampai 10.000 dalam lambang dan nama bilangan.",
     "Dari nama bilangan atau lambang bilangan, murid memilih bentuk pasangannya yang tepat sampai 10.000."),
    ("TP-MTK-B-K3-B.2", "KM-MTK-B-K3-B.2-03", "IDR-MTK-B-K3-B.2-KM03-I01", "b_place_value", "compare_order",
     "Membandingkan dan mengurutkan bilangan cacah sampai 10.000 berdasarkan nilai tempat.",
     "Dari tiga bilangan cacah sampai 10.000, murid menentukan urutan dari yang terkecil atau terbesar."),
    ("TP-MTK-B-K3-B.2", "KM-MTK-B-K3-B.2-04", "IDR-MTK-B-K3-B.2-KM04-I01", "b_place_value", "compose_decompose",
     "Menyusun dan menguraikan bilangan cacah sampai 10.000 menurut nilai tempat.",
     "Dari representasi nilai ribuan, ratusan, puluhan, dan satuan, murid menentukan bilangan yang disusun atau uraian nilai tempatnya."),
    ("TP-MTK-B-K3-A.2", "KM-MTK-B-K3-A.2-02", "IDR-MTK-B-K3-A.2-KM02-I01", "b_patterns_add_sub_100", "picture_patterns",
     "Mengidentifikasi, meniru, dan mengembangkan pola gambar atau objek sederhana.",
     "Dari urutan gambar berulang atau bertambah, murid menentukan gambar berikutnya berdasarkan aturan pola."),
]


def read_source():
    lines = (ROOT / "hierarki_CP_ATP_TP_KM_Indikator.md").read_text(encoding="utf-8-sig").splitlines()
    classes = {"III":3,"IV":4,"V":5,"VI":6}
    source, statements = {}, {}
    for line in lines:
        if "| `TP-MTK-" not in line or "| `ATP-MTK-" not in line:
            continue
        c = [x.strip().replace("`", "") for x in line.strip().strip("|").split("|")]
        if len(c) >= 6 and c[3].startswith("TP-MTK-"):
            source[c[3]] = {"kelas": classes[c[1]], "atp_id": c[2], "cp_id": c[4], "contoh_atp": c[5]}
    for line in lines:
        if line.startswith("| `TP-MTK-"):
            c = [x.strip().replace("`", "") for x in line.strip().strip("|").split("|")]
            if len(c) == 2 and c[0].startswith("TP-MTK-"):
                statements[c[0]] = c[1]
    if len(source) != 57 or set(source) != set(statements):
        raise ValueError(f"Jumlah/pemetaan TP berubah: source={len(source)}, rumusan={len(statements)}")
    return source, statements


def clean_choice(answer, candidates):
    values = []
    for value in candidates:
        if value != answer and value not in values:
            values.append(value)
    if isinstance(answer, (int, float)):
        step = 1
        while len(values) < 2:
            for value in (answer + step, answer - step):
                if value != answer and value not in values:
                    values.append(value)
                    if len(values) == 2:
                        break
            step += 1
    if len(values) < 2:
        raise ValueError(f"Pengecoh tidak cukup unik untuk jawaban {answer!r}: {candidates!r}")
    return values[:2]


def bounded_number_distractors(value, low, high):
    """Return two nearby, distinct integers inside an indicator's domain."""
    result = []
    for offset in (1000, -1000, 2000, -2000, 100, -100, 10, -10, 1, -1):
        candidate = value + offset
        if low <= candidate <= high and candidate != value and candidate not in result:
            result.append(candidate)
        if len(result) == 2:
            return result
    raise ValueError(f"Tidak cukup pengecoh dalam domain {low}–{high} untuk {value}")


def number_words(n):
    small = ["nol","satu","dua","tiga","empat","lima","enam","tujuh","delapan","sembilan",
             "sepuluh","sebelas","dua belas","tiga belas","empat belas","lima belas","enam belas",
             "tujuh belas","delapan belas","sembilan belas"]
    if n < 20: return small[n]
    if n < 100:
        return ("dua puluh","tiga puluh","empat puluh","lima puluh","enam puluh","tujuh puluh","delapan puluh","sembilan puluh")[n//10-2] + ("" if n%10==0 else " " + small[n%10])
    if n < 1000:
        h=n//100; tail=n%100
        return ("seratus" if h==1 else small[h]+" ratus") + ("" if not tail else " "+number_words(tail))
    if n < 1_000_000:
        th=n//1000; tail=n%1000
        return ("seribu" if th==1 else number_words(th)+" ribu") + ("" if not tail else " "+number_words(tail))
    return "satu juta"


def spec_for(template, seed, mode=None):
    s = seed
    def pack(q, ans, wrong, data, desc, explain):
        return {"_prebuilt":True,"question":q,"answer":ans,"distractors":clean_choice(ans,wrong),"rotation":s%3,
                "explanation":explain,"concept":"Baca informasi pada stimulus, tentukan hubungan matematika yang digunakan, lalu periksa kembali hasilnya.",
                "transfer":"Keterampilan ini membantu murid menafsirkan bilangan, ukuran, bentuk, atau data pada situasi sehari-hari.",
                "visual_data":{**data,"_deskripsi":desc}}
    # Bilangan dan nilai tempat.
    if "number_sense" in template or template in {"b_place_value","b_decimal_sense","c_read_write_1000000","c_place_value_1000000","c_decimal_compare"}:
        if template == "c_place_value_1000000" and mode == "compare_order":
            a=100_000+(s*7919)%899_000; b=100_000+((s*7919+137)%899_000)
            if a==b: b=100_000+((b-100_000+1)%899_000)
            nums=[a,b]; ans=max(nums) if s%2 else min(nums)
            wrong=[value for value in nums if value!=ans]
            for candidate in (ans+1,ans-1,ans+2,ans-2):
                if 0<=candidate<=1_000_000 and candidate!=ans and candidate not in wrong:
                    wrong.append(candidate)
                if len(wrong)==2: break
            return pack(f"Manakah yang lebih {'besar' if s%2 else 'kecil'}: {a:,} atau {b:,}?".replace(",","."),ans,wrong,{"bilangan":nums,"tugas":"membandingkan"},f"Dua kartu bilangan: {a:,} dan {b:,}.".replace(",","."),f"Dengan membandingkan nilai tempat, bilangan yang lebih {'besar' if s%2 else 'kecil'} adalah {ans:,}.".replace(",","."))
        if mode in {"compare_order","number_line","estimate"} or template in {"b_decimal_sense","c_decimal_compare"}:
            if template in {"c_decimal_compare","b_decimal_sense"}:
                hundredths={1+(s*3)%98,1+(s*7+13)%98,1+(s*11+29)%98}
                candidate=1
                while len(hundredths)<3:
                    hundredths.add(candidate); candidate+=1
                vals=sorted(Fraction(x,100) for x in hundredths)
                rendered=[f"{x.numerator/x.denominator:.2f}".replace(".",",") for x in vals]
                ans=rendered[-1] if s%2 else rendered[0]
                return pack(f"Bilangan desimal manakah yang {'terbesar' if s%2 else 'terkecil'}?",ans,[rendered[1],rendered[0] if s%2 else rendered[-1]],{"desimal":rendered},f"Garis bilangan desimal menunjukkan {', '.join(rendered)}.",f"Urutannya dari kecil ke besar adalah {', '.join(rendered)}.")
            nums = [1000 + ((s*37+i*113)%8999) for i in range(3)]
            nums = sorted(set(nums))
            while len(nums)<3: nums.append(nums[-1]+101)
            ans = nums[-1] if s%2 else nums[0]
            return pack(f"Manakah bilangan {'terbesar' if s%2 else 'terkecil'} pada kartu?", ans, [nums[1], nums[0] if s%2 else nums[-1]], {"bilangan":nums}, f"Tiga kartu bilangan: {nums[0]}, {nums[1]}, dan {nums[2]}.", f"Urutan bilangan adalah {', '.join(map(str,nums))}; jawabannya {ans}.")
        if mode == "number_line" and template == "b_number_sense":
            low = 1000 * (1 + s % 8); high = low + 1000; target = low + 1 + (s * 137) % 999
            ans = f"{low:,}–{high:,}".replace(",", ".")
            candidates = [f"{max(0,low-1000):,}–{low:,}".replace(",", "."), ans, f"{high:,}–{min(10000,high+1000):,}".replace(",", ".")]
            return pack(f"Bilangan {target:,} berada di antara dua ribuan yang mana?".replace(",", "."), ans, [x for x in candidates if x != ans], {"bilangan":target,"batas_awal":low,"batas_akhir":high,"jumlah_bagian":10,"posisi_titik":(target-low)//100}, f"Garis bilangan bertanda tiap 100 dari {low:,} sampai {high:,}; titik target berada pada {target:,}.".replace(",", "."), f"{target:,} berada di antara {low:,} dan {high:,}.".replace(",", "."))
        if mode == "estimate" and template == "b_number_sense":
            target=1000+(s*173)%9000; rounded=round(target/1000)*1000; candidates=sorted({max(0,rounded-1000),rounded,min(10000,rounded+1000)})
            answer=f"sekitar {rounded:,}".replace(",", ".")
            wrong=[f"sekitar {x:,}".replace(",", ".") for x in candidates if x!=rounded]
            return pack(f"Perkiraan ke ribuan terdekat dari {target:,} adalah?".replace(",", "."),answer,wrong,{"bilangan":target,"acuan":1000,"hasil_perkiraan":rounded},f"Garis bilangan menunjukkan {target:,} di antara ribuan terdekat.".replace(",", "."),f"{target:,} dibulatkan ke ribuan terdekat menjadi {rounded:,}.".replace(",", "."))
        if mode == "read_write" and template == "b_place_value":
            # Fase B B.2-KM02 dibatasi TP sampai 10.000. Jangan memakai ruang
            # parameter sejuta yang hanya sesuai untuk template Fase C.
            low, high = 1, 10_000
            n=low+(s*7919)%(high-low+1); words=number_words(n)
            distractor_values=bounded_number_distractors(n, low, high)
            if s%2:
                return pack(f"Bagaimana menulis bilangan {n:,} dengan kata-kata?".replace(",","."),words,[number_words(x) for x in distractor_values],{"bilangan":n,"nama":words},f"Kartu angka {n:,} untuk ditulis dengan kata-kata.".replace(",","."),f"Bilangan {n:,} dibaca '{words}'.".replace(",","."))
            return pack(f"Bagaimana lambang bilangan dari '{words}'?", n, distractor_values, {"bilangan":n,"nama":words}, f"Kartu nama bilangan '{words}'.", f"Nama bilangan '{words}' menyatakan {n:,}.")
        if mode == "digit_place_value" and template == "b_place_value":
            pos=("ribuan","ratusan","puluhan")[s%3]
            power={"ribuan":1000,"ratusan":100,"puluhan":10}[pos]
            digit=1+(s%9); n=digit*power + (s*137)%(power if power>1 else 1)
            if pos=="ratusan": n+=1000
            if pos=="puluhan": n+=1000+100*(1+(s*3)%9)
            answer=digit*power
            return pack(f"Berapa nilai angka {digit} pada posisi {pos} dalam bilangan {n:,}?".replace(",","."),answer,[answer+power,max(0,answer-power)],{"bilangan":n,"posisi":pos,"digit":digit},f"Kartu bilangan {n:,} pada tabel nilai tempat, tanpa penyorotan atau label jawaban.".replace(",","."),f"Angka {digit} pada posisi {pos} bernilai {digit} × {power} = {answer}.")
        if template == "c_read_write_1000000":
            n=12000+(s*7919)%987000; words=number_words(n)
            if s%2:
                return pack(f"Bagaimana menulis bilangan {n:,} dengan kata-kata?".replace(",","."),words,[number_words(max(0,n-1000)),number_words(n+1000)],{"bilangan":n,"nama":words},f"Kartu angka {n:,} untuk ditulis dengan kata-kata.".replace(",","."),f"Bilangan {n:,} dibaca '{words}'.".replace(",","."))
            wrong=[number_words(max(0,n-1000)), number_words(n+1000)]
            return pack(f"Bagaimana lambang bilangan dari '{words}'?", n, [n-1000,n+1000], {"bilangan":n,"nama":words}, f"Kartu nama bilangan '{words}'.", f"Nama bilangan '{words}' menyatakan {n:,}.")
        if mode == "compose_decompose":
            n=1000+(s*71)%8999; thousands=n//1000*1000; hundreds=n//100%10*100; tens=n//10%10*10; ones=n%10
            ans=n; return pack(f"Berapakah bilangan dari {thousands} + {hundreds} + {tens} + {ones}?",ans,[ans+10,ans-10],{"nilai_tempat":[thousands,hundreds,tens,ones]},f"Kartu uraian nilai tempat: {thousands} + {hundreds} + {tens} + {ones}.",f"Jumlah nilai tempat tersebut adalah {ans}.")
        n=(100_000+(s*7919)%899_999) if template=="c_place_value_1000000" else (1000+(s*47)%8999)
        if template=="c_place_value_1000000":
            n=100_000+(s*7919)%800_000
            task={"compare_order":1,"sort":2,"compose":3,"decompose":4,"digit_place_value":0}.get(mode,s%5)
            if task==1:
                nums=sorted({n,n+113,n+257}); ans=nums[-1] if s%2 else nums[0]
                return pack(f"Manakah bilangan {'terbesar' if s%2 else 'terkecil'}: {nums[0]:,}, {nums[1]:,}, atau {nums[2]:,}?".replace(",","."),ans,[nums[1],nums[0] if s%2 else nums[-1]],{"bilangan":nums,"tugas":"membandingkan"},f"Tiga kartu bilangan: {', '.join(f'{x:,}'.replace(',', '.') for x in nums)}.",f"Urutannya dari kecil ke besar adalah {', '.join(f'{x:,}'.replace(',', '.') for x in nums)}.")
            if task==2:
                nums=sorted({n,n+113,n+257}); ordered=nums if s%2 else list(reversed(nums)); ans=", ".join(f"{x:,}".replace(",",".") for x in ordered)
                wrong=[", ".join(f"{x:,}".replace(",",".") for x in [ordered[1],ordered[0],ordered[2]]),", ".join(f"{x:,}".replace(",",".") for x in reversed(ordered))]
                return pack(f"Urutkan dari {'terkecil ke terbesar' if s%2 else 'terbesar ke terkecil'}: {nums[0]:,}, {nums[1]:,}, {nums[2]:,}.".replace(",","."),ans,wrong,{"bilangan":nums,"tugas":"mengurutkan","arah":"naik" if s%2 else "turun"},f"Tiga kartu bilangan: {', '.join(f'{x:,}'.replace(',', '.') for x in nums)}.",f"Urutannya adalah {ans}.")
            if task in (3,4):
                powers=[100000,10000,1000,100,10,1]; parts=[(n//p%10)*p for p in powers]
                if task==3:
                    ans=n; q=f"Berapakah bilangan dari {' + '.join(map(str,parts))}?"; shown=parts; explanation=f"Jumlah nilai tempat tersebut adalah {n}."
                else:
                    ans=" + ".join(map(str,parts)); q=f"Uraikan bilangan {n:,} menurut nilai tempat.".replace(",","."); shown=n; explanation=f"Uraiannya adalah {ans}."
                return pack(q,ans,[n+1,n-1] if task==3 else [f"{n+1:,}".replace(",","."),f"{n-1:,}".replace(",",".")],{"bilangan":shown,"tugas":"menyusun" if task==3 else "menguraikan","bagian":parts},f"Kartu nilai tempat menampilkan {n:,}.".replace(",","."),explanation)
        pos=("ratusan ribu","puluhan ribu","ribuan","ratusan","puluhan","satuan")[s%6] if template=="c_place_value_1000000" else ("ribuan","ratusan","puluhan","satuan")[s%4]
        power={"ratusan ribu":100000,"puluhan ribu":10000,"ribuan":1000,"ratusan":100,"puluhan":10,"satuan":1}[pos]; digit=(n//power)%10; ans=digit*power
        return pack(f"Berapa nilai angka pada posisi {pos} dalam bilangan {n:,}?".replace(",","."),ans,[ans+power,max(0,ans-power)],{"bilangan":n,"posisi":pos,"digit":digit},f"Kartu bilangan {n:,} dengan posisi {pos} diberi penanda.".replace(",","."),f"Digit {digit} pada posisi {pos} bernilai {digit} × {power} = {ans}.")
    # Uang and arithmetic.
    if template in {"b_money_thousands","c_money"}:
        a=12+(s*7)%89; b=11+(s*13)%79; total=a+b; change=5+s%12; answer=total if s%2==0 else change
        q=f"Harga sebuah buku Rp{a*1000:,}. Harga pensil Rp{b*1000:,}. {'Berapa jumlah harga keduanya?' if s%2==0 else f'Jika dibayar Rp{(total+change)*1000:,}, berapa kembaliannya?'}".replace(",",".")
        data={"harga_ribuan":[a,b],"total_ribuan":a+b,"satuan":"ribuan rupiah"}
        answer_rp=answer*1000
        return pack(q,answer_rp,[answer_rp+1000, max(0,answer_rp-1000)],data,f"Dua label harga: Rp{a*1000:,} dan Rp{b*1000:,}.".replace(",","."),f"Jumlah harga adalah Rp{total*1000:,}; {'kembaliannya' if s%2 else 'jumlahnya'} Rp{answer_rp:,}.".replace(",","."))
    if template in {"b_add_sub_1000","b_mult_div_100","c_four_operations_100000","c_unknown_operations","c_operation_properties"}:
        if template == "c_operation_properties":
            a=8+s%17; b=3+(s*3)%11; c=2+s%7
            prop = mode if mode in {"komutatif", "asosiatif", "distributif"} else ("komutatif", "asosiatif", "distributif")[s%3]
            if prop=="komutatif": lhs=f"{a} + {b}"; rhs=f"{b} + {a}"
            elif prop=="asosiatif": lhs=f"({a} + {b}) + {c}"; rhs=f"{a} + ({b} + {c})"
            else: prop="distributif"; lhs=f"{a} × ({b} + {c})"; rhs=f"{a} × {b} + {a} × {c}"
            return pack(f"Sifat operasi apa yang ditunjukkan oleh {lhs} = {rhs}?", prop, [x for x in ("komutatif","asosiatif","distributif") if x!=prop][:2], {"sisi_kiri":lhs,"sisi_kanan":rhs,"sifat":prop}, f"Dua bentuk perhitungan yang setara: {lhs} dan {rhs}.", f"Kesetaraan tersebut menunjukkan sifat {prop}.")
        if template == "c_unknown_operations":
            op={"add":"+","subtract":"−","multiply":"×","divide":"÷"}.get(mode, ("+","−","×","÷")[s%4])
            if op=="+":
                ans=30+s%400; b=5+(s*7)%200; expr=f"□ + {b} = {ans+b}"
            elif op=="−":
                ans=100+s%500; b=5+(s*7)%min(200,ans); expr=f"□ − {b} = {ans-b}"
            elif op=="×":
                ans=2+s%30; b=2+(s*7)%19; expr=f"□ × {b} = {ans*b}"
            else:
                result=2+s%70; b=2+(s*3)%12; ans=result*b; expr=f"□ ÷ {b} = {result}"
            return pack(f"Nilai kotak pada {expr} adalah berapa?",ans,[ans+1,max(0,ans-1)],{"kalimat":expr,"operasi":op},f"Kartu kalimat matematika {expr}.",f"Dengan menggunakan operasi kebalikan, nilai kotak adalah {ans}.")
        if template=="b_mult_div_100":
            op={"multiply":"×","divide":"÷"}.get(mode, ("×","÷")[s%2]); idx=(s%40) if mode in {"multiply","divide"} else (s%40)//2; a=2+idx%8; b=2+(idx//8)%5
            if op=="×": left,right,ans=a,b,a*b
            else: left,right,ans=a*b,b,a
            return pack(f"Hitung {left} {op} {right}.",ans,[ans+1,max(0,ans-1)],{"a":left,"operator":op,"b":right},f"Kartu operasi {left} {op} {right}.",f"{left} {op} {right} = {ans}.")
        op=({"add":"+","subtract":"−","multiply":"×","divide":"÷"}.get(mode, ("+","−","×","÷")[s%4]) if template=="c_four_operations_100000" else {"add":"+","subtract":"−"}.get(mode, ("+","−")[s%2]))
        if op=="+": a=1000+s%39000; b=1500+(s*19)%30000; ans=a+b
        elif op=="−": a=10000+s%50000; b=1000+(s*7)%min(20000,a-1000); ans=a-b
        elif op=="×": a=12+s%240; b=2+(s*7)%20; ans=a*b
        else: b=2+(s*5)%20; ans=20+s%300; a=b*ans
        return pack(f"Hitung {a} {op} {b}.",ans,[ans+max(1,b),max(0,ans-max(1,b))],{"a":a,"operator":op,"b":b},f"Kartu operasi {a} {op} {b} dengan ruang hasil kosong.",f"{a} {op} {b} = {ans}.")
    # Fractions.
    if "fraction" in template or "pecahan" in template or "tenths_hundredths" in template:
        d=2+s%39; n=1+(s*7+s//39)%(d-1); f=Fraction(n,d)
        if template in {"c_fraction_compare","b_fraction_compare"}:
            if template=="b_fraction_compare":
                if s%2==0: n=1; n2=1; d2=d+1
                else: d2=d; n2=1+(s*5)%(d2-1)
                if d2==d and n2==n:
                    if d>2: n2=1+(n2%(d-1))
                    else: d2=d+1; n2=1
            else: d2=d+1; n2=1+(s*5)%(d2-1)
            if template=="c_fraction_compare" and s%2:
                n=d+(1+s%(d-1))
            f=Fraction(n,d); f2=Fraction(n2,d2); ans="pecahan pertama" if f>f2 else "pecahan kedua" if f<f2 else "nilainya sama"
            wrong=["pecahan kedua","nilainya sama"] if ans=="pecahan pertama" else ["pecahan pertama","nilainya sama"] if ans=="pecahan kedua" else ["pecahan pertama","pecahan kedua"]
            fmt=lambda x: (f"{x.numerator//x.denominator} {Fraction(x.numerator%x.denominator,x.denominator).numerator}/{Fraction(x.numerator%x.denominator,x.denominator).denominator}" if x.numerator%x.denominator else str(x.numerator//x.denominator)) if x>=1 else f"{x.numerator}/{x.denominator}"
            text1,text2=fmt(f),fmt(f2)
            return pack(f"Manakah yang lebih besar: {text1} atau {text2}?",ans,wrong,{"pecahan":[[n,d],[n2,d2]]},f"Dua model pecahan menampilkan {text1} dan {text2}.",f"{text1} = {float(f):.3f} dan {text2} = {float(f2):.3f}; {ans}.")
        if template in {"c_fraction_add_sub","c_fraction_mult_div"}:
            n2=1+(s*7)%d; natural=2+s%8
            if "add_sub" in template:
                d2=(d+1 if d<10 else 12) if (mode == "different_denominator" or (mode is None and s%2)) else d
                n2=1+(s*7)%(d2-1); f2=Fraction(n2,d2); op={"add":"+","subtract":"−"}.get(mode, ("+","−")[s%2]); result=f+f2 if op=="+" else f-f2
                if op=="−" and result < 0:
                    f, f2 = f2, f
                    n, d, n2, d2 = f.numerator, f.denominator, f2.numerator, f2.denominator
                    result=f-f2
                q=f"Hitung {n}/{d} {op} {n2}/{d2}."; shown=[[n,d],[n2,d2]]
            else:
                op={"multiply":"×","divide":"÷"}.get(mode, ("×","÷")[s%2])
                if op=="×": result=f*natural; q=f"Hitung {n}/{d} × {natural}."; shown=[[n,d],natural]
                else: result=Fraction(natural,1)/f; q=f"Hitung {natural} ÷ {n}/{d}."; shown=[natural,[n,d]]
            ans=f"{result.numerator}/{result.denominator}"
            wrong_num=result.numerator+2 if result.numerator==0 else max(0,result.numerator-1)
            return pack(q,ans,[f"{result.numerator+1}/{result.denominator}",f"{wrong_num}/{result.denominator}"],{"pecahan":shown,"operator":op},f"Model pecahan menampilkan {n}/{d} dan bilangan yang digunakan dalam operasi.",f"Hasil operasi adalah {ans} setelah disederhanakan.")
        if template=="b_equivalent_fractions":
            factor=2+s%5; eq=Fraction(n*factor,d*factor); ans=f"{eq.numerator}/{eq.denominator}"
            return pack(f"Pecahan manakah yang senilai dengan {n}/{d}?",ans,[f"{eq.numerator+1}/{eq.denominator}",f"{eq.numerator}/{eq.denominator+1}"],{"pecahan_asal":[n,d],"pecahan_senilai":[eq.numerator,eq.denominator]},f"Model pecahan menampilkan {n} dari {d} bagian yang sama besar.",f"{n}/{d} = {eq.numerator}/{eq.denominator}.")
        if template in {"c_fraction_conversion","b_tenths_hundredths_percent"}:
            if template=="b_tenths_hundredths_percent":
                i=s%40
                if i<10: d=10; n=i+1
                else: d=100; n=1+(i*7)%99
                f=Fraction(n,d)
            else:
                i=s%40
                if i<10: d=10; n=i+1
                elif i<20: d=20; n=i+1
                elif i<30: d=25; n=d+(i-19)
                else: d=50; n=d+(i-29)
                f=Fraction(n,d)
            factor=2+s%5; eq=Fraction(n*factor,d*factor); decimal=f"{float(f):.2f}".replace(".",","); pct=int(f*100)
            whole=n//d; remainder=Fraction(n%d,d)
            mixed=(str(whole) if remainder.numerator==0 else f"{whole} {remainder.numerator}/{remainder.denominator}") if n>=d else f"{n}/{d}"
            if template=="b_tenths_hundredths_percent":
                ans=f"{decimal}; {pct}%"
                return pack(f"Pilih bentuk desimal dan persen yang setara dengan {n}/{d}.",ans,[f"{decimal}; {pct+1}%",f"{decimal}; {max(0,pct-1)}%"],{"pecahan_asal":[n,d],"desimal":decimal,"persen":pct},f"Model pecahan menampilkan {n} dari {d} bagian sama besar.",f"{n}/{d} = {decimal} = {pct}%.")
            ans=f"{mixed}; {decimal}; {pct}%"
            return pack(f"Pilih bentuk pecahan campuran, desimal, dan persen yang setara dengan {n}/{d}.",ans,[f"{mixed}; {decimal}; {pct+1}%",f"{mixed}; {decimal}; {max(0,pct-1)}%"],{"pecahan_asal":[n,d],"pecahan_senilai":[eq.numerator,eq.denominator],"pecahan_campuran":mixed,"desimal":decimal,"persen":pct},f"Model pecahan menampilkan {n} dari {d} bagian sama besar.",f"{n}/{d} = {mixed} = {decimal} = {pct}%.")
        ans=f"{f.numerator}/{f.denominator}"
        return pack(f"Pecahan manakah yang senilai dengan {n}/{d}?",ans,[f"{n+1}/{d}",f"{n}/{d+1}"],{"pecahan":[n,d]},f"Model batang menunjukkan {n} dari {d} bagian yang sama besar.",f"Pecahan senilai diperoleh dengan mengalikan pembilang dan penyebut dengan bilangan yang sama.")
    # Ratios and proportion.
    if template in {"c_ratio_language","c_equivalent_ratio_table","c_unit_rate","c_part_part_whole_ratio","c_ratio_word_problems","c_proportion"}:
        a=2+s%12; b=3+(s*5)%13; k=2+s%6
        if template=="c_unit_rate": ans=f"{a} per 1"; q=f"{a*k} benda dibagi sama rata ke dalam {k} paket. Berapa benda per paket?"; value=a
        elif template=="c_part_part_whole_ratio":
            whole=a+b; ans=f"{a}:{whole}" if s%2 else f"{a}:{b}"
            q=f"Ada {a} kelereng merah dan {b} biru. Berapa rasio merah terhadap {'seluruh kelereng' if s%2 else 'kelereng biru'}?"; value=None
        elif template=="c_ratio_language": ans=f"{a}:{b}"; q=f"Suatu kelompok memiliki {a} bola merah dan {b} bola biru. Bagaimana rasio merah terhadap biru?"; value=None
        elif template=="c_ratio_word_problems": ans=b*k; q=f"Resep untuk {a} porsi memakai {b} sendok tepung. Berapa sendok diperlukan untuk {a*k} porsi jika rasionya tetap?"; value=ans
        elif template=="c_proportion": ans=b*k; q=f"Jika {a} buku berharga Rp{b*1000:,}, berapa harga {a*k} buku dengan harga satuan tetap?".replace(",","."); value=ans
        elif template=="c_equivalent_ratio_table": ans=b*k; q=f"Pada tabel rasio, {a} kotak berpasangan dengan {b} kartu. Berapa kartu untuk {a*k} kotak?"; value=ans
        else:
            ans=b*k; q=f"Tabel rasio menunjukkan {a} barang berpasangan dengan {b} token. Berapa token untuk {k*a} barang jika rasionya tetap?"; value=ans
        distract=[f"{a}:{b+1}",f"{a+1}:{b}"] if value is None else [value+1,max(0,value-1)]
        return pack(q,ans,distract,{"rasio":[a,b],"faktor":k},f"Tabel rasio dengan pasangan nilai {a} dan {b}, serta faktor skala {k}.",f"Rasio yang digunakan adalah {a}:{b}; setelah menerapkan faktor skala {k}, nilai yang dicari adalah {ans}.")
    # Time and measurement.
    if "duration" in template or "clock" in template or "time" in template or template in {"b_measure_standard","b_unit_conversion","b_area_volume","c_perimeter_area"}:
        if "clock" in template:
            hour=1+s%12; minute=(s*7)%60; ans=f"{hour:02d}.{minute:02d}"; return pack(f"Pukul berapa yang ditunjukkan jarum jam?",ans,[f"{(hour%12)+1:02d}.{minute:02d}",f"{hour:02d}.{(minute+5)%60:02d}"],{"jam":hour,"menit":minute},f"Jam analog menunjukkan jarum pendek pada {hour} dan jarum panjang pada menit ke-{minute}.",f"Jarum pendek menunjukkan jam {hour}; jarum panjang menunjukkan menit {minute}.")
        if "duration" in template:
            start=8*60+(s*13)%300; dur=20+(s*7)%180; ans=dur; end=start+dur
            return pack(f"Kegiatan mulai pukul {start//60:02d}.{start%60:02d} dan selesai pukul {end//60:02d}.{end%60:02d}. Berapa menit durasinya?",ans,[ans+10,max(1,ans-10)],{"mulai_menit":start,"selesai_menit":end},f"Garis waktu dari pukul {start//60:02d}.{start%60:02d} sampai {end//60:02d}.{end%60:02d}.",f"Selisih waktu selesai dan mulai adalah {end-start} menit.")
        if template=="c_perimeter_area":
            task=s%4; idx=s//4
            if task==0:
                p=4+idx; l=3+(idx*3)%17; ans=2*(p+l) if idx%2 else p*l; what="keliling" if idx%2 else "luas"
                return pack(f"Bangun persegi panjang memiliki panjang {p} cm dan lebar {l} cm. Berapa {what}-nya?",ans,[ans+2,max(1,ans-2)],{"panjang_cm":p,"lebar_cm":l,"yang_dicari":what},f"Persegi panjang pada petak memiliki panjang {p} cm dan lebar {l} cm.",f"{what.capitalize()} persegi panjang adalah {ans} {'cm' if what=='keliling' else 'cm²'}.")
            if task==1:
                side=3+idx; ans=4*side if idx%2 else side*side; what="keliling" if idx%2 else "luas"
                return pack(f"Persegi memiliki sisi {side} cm. Berapa {what}-nya?",ans,[ans+side,max(1,ans-side)],{"sisi_cm":side,"yang_dicari":what},f"Persegi pada petak memiliki panjang setiap sisi {side} cm.",f"{what.capitalize()} persegi adalah {ans} {'cm' if what=='keliling' else 'cm²'}.")
            if task==2:
                a=3+idx; b=4+idx%11; c=a+b-1; ans=a+b+c
                return pack(f"Segitiga memiliki sisi {a} cm, {b} cm, dan {c} cm. Berapa kelilingnya?",ans,[ans+2,ans-2],{"sisi_cm":[a,b,c],"yang_dicari":"keliling"},f"Segitiga dengan panjang sisi {a} cm, {b} cm, dan {c} cm.",f"Keliling segitiga adalah {a} + {b} + {c} = {ans} cm.")
            a=2+idx; b=3+idx%9; c=2+(idx*3)%8; d=3+(idx*5)%7; ans=a*b+c*d
            return pack(f"Bangun gabungan terdiri dari dua persegi panjang berukuran {a} × {b} cm dan {c} × {d} cm. Berapa luas seluruhnya?",ans,[ans+a,ans+c],{"ukuran_bagian":[[a,b],[c,d]],"yang_dicari":"luas gabungan"},f"Dua persegi panjang yang digabungkan memiliki ukuran {a} × {b} petak dan {c} × {d} petak.",f"Luas gabungan adalah {a} × {b} + {c} × {d} = {ans} cm².")
        if template in {"c_time_conversion","c_duration_problems"}:
            if template=="c_time_conversion":
                unit_kind=s%5
                if unit_kind==0:
                    hours=1+s%24; ans=hours*60; return pack(f"Berapa menit dalam {hours} jam?",ans,[ans+60,max(0,ans-60)],{"jam":hours,"konversi":"1 jam = 60 menit"},f"Kartu konversi waktu {hours} jam ke menit.",f"{hours} × 60 = {ans} menit.")
                if unit_kind==1:
                    mins=2+s%90; ans=mins*60; return pack(f"Berapa detik dalam {mins} menit?",ans,[ans+60,max(0,ans-60)],{"menit":mins,"konversi":"1 menit = 60 detik"},f"Kartu konversi waktu {mins} menit ke detik.",f"{mins} × 60 = {ans} detik.")
                if unit_kind==2:
                    days=2+(s//5)%20; ans=days*24; return pack(f"Berapa jam dalam {days} hari?",ans,[ans+24,max(0,ans-24)],{"hari":days,"konversi":"1 hari = 24 jam"},f"Kartu konversi waktu {days} hari ke jam.",f"{days} × 24 = {ans} jam.")
                if unit_kind==3:
                    months=2+(s//5)%36; ans=months*30; return pack(f"Berapa hari dalam {months} bulan jika 1 bulan dihitung 30 hari?",ans,[ans+30,max(0,ans-30)],{"bulan":months,"konversi":"1 bulan = 30 hari (asumsi soal)"},f"Kartu konversi {months} bulan ke hari dengan asumsi 30 hari per bulan.",f"Dengan asumsi soal, {months} × 30 = {ans} hari.")
                years=2+s%8; ans=years*8; return pack(f"Berapa windu dalam {years*8} tahun?",years,[years+1,max(1,years-1)],{"tahun":years*8,"konversi":"1 windu = 8 tahun"},f"Kartu konversi {years*8} tahun ke windu.",f"{years*8} ÷ 8 = {years} windu.")
            hours=1+s%10; ans=hours*60; return pack(f"Berapa menit dalam {hours} jam?",ans,[ans+60,max(0,ans-60)],{"jam":hours,"konversi":"1 jam = 60 menit"},f"Kartu konversi waktu {hours} jam ke menit.",f"{hours} × 60 = {ans} menit.")
        if template=="b_unit_conversion":
            if s%2: a=1+s%40; ans=a*100; unit="m"; result_unit="cm"; q=f"Berapa sentimeter dalam {a} meter?"
            else: a=1+s%40; ans=a*1000; unit="kg"; result_unit="g"; q=f"Berapa gram dalam {a} kilogram?"
            return pack(q,ans,[ans+100,max(0,ans-100)],{"nilai":a,"satuan_awal":unit,"satuan_hasil":result_unit},f"Kartu pengukuran {a} {unit} untuk dikonversi menjadi {result_unit}.",f"1 {unit} = {100 if unit=='m' else 1000} {result_unit}, jadi hasilnya {ans} {result_unit}.")
        if template=="b_area_volume":
            idx=(s%40)//2
            if s%2:
                a=2+idx%9; b=2+(idx//9)%9; c=1+idx%7; ans=a*b*c
                return pack(f"Balok tersusun dari {a} × {b} × {c} kubus satuan. Berapa volumenya?",ans,[ans+a,ans+b],{"panjang":a,"lebar":b,"tinggi":c},f"Balok satuan berukuran {a} kolom, {b} baris, dan {c} lapis.",f"Volume = {a} × {b} × {c} = {ans} satuan kubik.")
            a=2+idx; b=2+(idx*3)%19; ans=a*b
            return pack(f"Persegi panjang berukuran {a} cm × {b} cm. Berapa luasnya?",ans,[ans+a,ans+b],{"panjang":a,"lebar":b,"satuan":"cm"},f"Petak persegi panjang berukuran {a} kolom dan {b} baris.",f"Luas = {a} × {b} = {ans} cm².")
        a=2+s%40; unit="cm" if s%2 else "g"; question=f"Berapa panjang benda pada penggaris?" if unit=="cm" else f"Berapa berat benda pada timbangan?"
        return pack(question,a,[a+1,max(0,a-1)],{"nilai":a,"satuan":unit},f"Alat ukur menunjukkan {a} {unit}.",f"Nilai pada skala alat adalah {a} {unit}.")
    # Angles and geometry.
    if "angle" in template or "shape" in template or "spatial" in template or "grid_map" in template or "compose_decompose" in template or "characteristics" in template:
        if "angle" in template:
            angle=20+s%140
            if template=="c_angle_types": angle=(tuple(range(20,90,3))+(90,)+tuple(range(95,140,3)))[s%40]
            if template=="c_angle_types": ans="lancip" if angle<90 else "siku-siku" if angle==90 else "tumpul"
            elif template=="c_unknown_angles": other=180-angle; ans=other
            else: ans=angle
            wrong=(['tumpul','siku-siku'] if ans=='lancip' else ['lancip','tumpul'] if ans=='siku-siku' else ['lancip','siku-siku']) if isinstance(ans,str) else [ans+10,max(0,ans-10)]
            if template=="c_angle_concept":
                ans="bukaan antara dua sinar yang bertemu pada satu titik"
                return pack(f"Pada gambar, ukuran sudut {angle}° menyatakan bukaan apa?",ans,["panjang salah satu sinar","jarak antara dua titik pada satu garis"],{"besar_sudut":angle,"definisi":ans},f"Dua sinar berpangkal sama membentuk bukaan {angle}°.","Besar sudut menyatakan ukuran bukaan antara dua sinar yang bertemu pada satu titik.")
            if template=="c_measure_angles":
                ans=angle
                return pack("Berapa besar sudut yang ditunjukkan pada busur derajat?",ans,wrong,{"besar_sudut":angle,"skala_busur":list(range(0,181,10))},f"Busur derajat menampilkan dua sinar dengan tanda skala tepat pada {angle}°.",f"Sinar kedua sejajar dengan tanda {angle}° pada busur derajat.")
            if template=="c_unknown_angles":
                return pack(f"Pada garis lurus, satu sudut berukuran {angle}°. Berapa besar sudut yang berdampingan dengannya?",ans,wrong,{"sudut_diketahui":angle,"sudut_dicari":ans,"jumlah_sudut_lurus":180},f"Dua sudut berdampingan membentuk garis lurus; satu sudut {angle}° dan satu sudut kosong.",f"Sudut pada garis lurus berjumlah 180°; sudut yang dicari 180° − {angle}° = {ans}°.")
            question=f"Sudut sebesar {angle}° pada gambar termasuk jenis apa?" if template=="c_angle_types" else "Besar sudut yang ditunjukkan pada gambar adalah berapa derajat?"
            return pack(question,ans,wrong,{"besar_sudut":angle},f"Dua sinar membentuk sudut {angle}°.",f"Besar sudut pada gambar adalah {angle}°; jenisnya {'lancip' if angle<90 else 'siku-siku' if angle==90 else 'tumpul'}.")
        if "grid_map" in template:
            x=1+s%10; y=1+(s//10)%10; ans=f"({x},{y})"; wrong=[f"({y},{x})",f"({x%10+1},{y})"]
            if wrong[0]==ans: wrong[0]=f"({x},{y%8+1})"
            return pack(f"Lokasi berada pada kolom {x} dan baris {y}. Koordinatnya?",ans,wrong,{"kolom":x,"baris":y},f"Peta berpetak dengan penanda pada kolom {x}, baris {y}.",f"Koordinat ditulis (kolom, baris), yaitu {ans}.")
        if "3d" in template:
            a=2+s%40; b=2+(s*3)%17; c=1+(s*7)%11; ans=a*b*c; return pack(f"Susunan kubus satuan berukuran {a} × {b} × {c}. Berapa kubus satuan yang menyusunnya?",ans,[ans+a,ans+b],{"panjang":a,"lebar":b,"tinggi":c},f"Susunan kubus berlapis dengan ukuran {a} × {b} × {c} kubus satuan.",f"Jumlah kubus satuan adalah {a} × {b} × {c} = {ans}.")
        if "spatial" in template:
            width=2+s%10; depth=2+(s//10)%10; height=1+(s//3)%8; view=("atas","depan","samping")[s%3]
            dims=(width,depth) if view=="atas" else (width,height) if view=="depan" else (depth,height); ans=dims[0]*dims[1]
            return pack(f"Balok kubus satuan memiliki lebar {width}, kedalaman {depth}, dan tinggi {height}. Berapa petak pada tampak {view}?",ans,[ans+dims[0],max(1,ans-dims[1])],{"lebar":width,"kedalaman":depth,"tinggi":height,"tampak":view},f"Susunan kubus berukuran lebar {width}, kedalaman {depth}, dan tinggi {height}; tampak {view} diminta.",f"Tampak {view} menunjukkan ukuran {dims[0]} × {dims[1]}, jadi ada {ans} petak.")
        if "compose_decompose" in template:
            a=2+s%20; b=2+(s//20*7+s*3)%20; ans=a+b; return pack(f"Bangun gabungan tersusun dari {a} dan {b} persegi satuan. Berapa jumlah seluruh persegi satuan?",ans,[ans+1,ans-1],{"bagian":[a,b]},f"Dua bagian bangun datar terdiri dari {a} dan {b} persegi satuan.",f"Jumlah persegi satuan adalah {a} + {b} = {ans}.")
        if template=="c_shape_characteristics":
            shapes={"persegi":{"sisi":4,"titik sudut":4,"sudut siku-siku":4,"pasangan sisi sejajar":2},"persegi panjang":{"sisi":4,"titik sudut":4,"sudut siku-siku":4,"pasangan sisi sejajar":2},"segitiga":{"sisi":3,"titik sudut":3,"sudut siku-siku":0,"pasangan sisi sejajar":0},"segilima":{"sisi":5,"titik sudut":5,"sudut siku-siku":0,"pasangan sisi sejajar":0},"segienam":{"sisi":6,"titik sudut":6,"sudut siku-siku":0,"pasangan sisi sejajar":3},"kubus":{"sisi":6,"titik sudut":8,"rusuk":12,"sisi berbentuk persegi":6},"balok":{"sisi":6,"titik sudut":8,"rusuk":12,"sisi berbentuk persegi panjang":6},"prisma segitiga":{"sisi":5,"titik sudut":6,"rusuk":9,"sisi berbentuk segitiga":2},"limas segiempat":{"sisi":5,"titik sudut":5,"rusuk":8,"sisi berbentuk segitiga":4},"tabung":{"sisi datar":2,"titik sudut":0,"rusuk lengkung":2,"bidang lengkung":1}}
            shape_names=list(shapes); shape=shape_names[(s//4)%len(shape_names)]; props=list(shapes[shape]); prop=props[s%len(props)]
            value=shapes[shape][prop]; ans=f"{value} {prop}"
            wrong=[f"{value+1} {prop}",f"{value+2 if value==0 else value-1} {prop}"]
            return pack(f"Berapa banyak {prop} yang dimiliki {shape}?",ans,wrong,{"bangun":shape,"sifat_ditanya":prop,"jumlah":value},f"Gambar {shape} dengan bagian yang dihitung ditandai untuk melihat {prop}.",f"{shape.capitalize()} memiliki {value} {prop}.")
        if template=="b_shape_properties":
            shapes={"segitiga sama sisi":{"sisi":3,"titik sudut":3,"sisi sama panjang":3,"sudut lancip":3},"segitiga sama kaki":{"sisi":3,"titik sudut":3,"sisi sama panjang":2,"pasangan sisi sama panjang":1},"segitiga siku-siku":{"sisi":3,"titik sudut":3,"sudut siku-siku":1,"sudut lancip":2},"segitiga sembarang":{"sisi":3,"titik sudut":3,"sisi sama panjang":0,"sudut siku-siku":0},"persegi":{"sisi":4,"titik sudut":4,"sudut siku-siku":4,"pasangan sisi sejajar":2},"persegi panjang":{"sisi":4,"titik sudut":4,"sudut siku-siku":4,"pasangan sisi sejajar":2},"belah ketupat":{"sisi":4,"titik sudut":4,"sisi sama panjang":4,"pasangan sisi sejajar":2},"jajar genjang":{"sisi":4,"titik sudut":4,"pasangan sisi sejajar":2,"sudut siku-siku":0},"trapesium":{"sisi":4,"titik sudut":4,"pasangan sisi sejajar":1,"sudut siku-siku":0},"segi lima":{"sisi":5,"titik sudut":5,"pasangan sisi sejajar":0,"sudut siku-siku":0}}
            names=list(shapes); shape=names[(s//4)%len(names)]; props=list(shapes[shape]); prop=props[s%len(props)]; value=shapes[shape][prop]; ans=f"{value} {prop}"
            wrong=[f"{value+1} {prop}",f"{value+2 if value==0 else value-1} {prop}"]
            return pack(f"Berapa banyak {prop} yang dimiliki {shape}?",ans,wrong,{"bangun":shape,"sifat_ditanya":prop,"jumlah":value},f"Gambar {shape} dengan penanda visual pada {prop}.",f"{shape.capitalize()} memiliki {value} {prop}.")
        sides=(3,4,5,6,8)[s%5]; ans=sides; return pack(f"Bangun datar pada kartu memiliki {sides} sisi. Berapa banyak sisinya?",ans,[ans+1,ans-1],{"sisi":sides,"titik_sudut":sides},f"Bangun datar dengan {sides} sisi dan {sides} titik sudut.",f"Bangun tersebut memiliki {sides} sisi.")
    # Tables, charts, and likelihood.
    if "data" in template or "probability" in template or template in {"b_data_present","b_data_analyze"}:
        values=[2+s%17,20+(s*3)%23,45+(s*7)%29]; labels=["apel","jeruk","mangga"]
        if template=="b_data_present":
            ans="piktogram" if s%2 else "diagram batang"
            wrong=["diagram batang","tabel frekuensi"] if ans=="piktogram" else ["piktogram","tabel frekuensi"]
            clue="satu ikon untuk tiap benda" if ans=="piktogram" else "batang terpisah untuk membandingkan kategori"
            return pack(f"Data buku cerita {values[0]}, sains {values[1]}, dan atlas {values[2]} ditampilkan dengan {clue}. Disebut apa bentuk penyajiannya?",ans,wrong,{"kategori":["cerita","sains","atlas"],"jumlah":values},f"Data tiga kategori buku: cerita {values[0]}, sains {values[1]}, atlas {values[2]}.",f"Bentuk penyajian dengan {clue} adalah {ans}.")
        if "probability" in template:
            total=sum(values); best=max(values); ans=labels[values.index(best)] if template=="c_probability_compare" else f"{best}/{total}"
            if template=="c_probability_scale":
                total=10+(s//5)%20; scale=("tidak mungkin","kurang mungkin","mungkin","sangat mungkin","pasti")[s%5]
                favorable=(0,max(1,round(total*.2)),max(1,round(total*.5)),total-1,total)[s%5]
                ans=scale; return pack(f"Dari {total} tiket yang sama peluangnya, {favorable} berhadiah. Bagaimana kemungkinan mendapat hadiah?",ans,[x for x in ("tidak mungkin","kurang mungkin","mungkin","sangat mungkin","pasti") if x!=ans][:2],{"hasil_menguntungkan":favorable,"total_hasil":total},f"Peluang pada gambar: {favorable} dari {total} tiket berhadiah.",f"Dari {favorable} hasil menguntungkan di antara {total} tiket, kejadian dikategorikan {scale}.")
            wrong=[x for x in labels if x!=ans] if template=="c_probability_compare" else [f"{max(1,best-1)}/{total}",f"{best+1}/{total}"]
            return pack(f"Dalam kantong ada {values[0]} kelereng merah, {values[1]} biru, dan {values[2]} hijau. {('Warna mana paling mungkin terambil?' if template=='c_probability_compare' else 'Berapa peluang mengambil warna yang jumlahnya paling banyak?')}",ans,wrong,{"warna":labels,"jumlah":values},f"Kantong berisi kelereng merah {values[0]}, biru {values[1]}, dan hijau {values[2]}.",f"Jumlah seluruh benda {total}; warna/jumlah terbesar adalah {labels[values.index(best)]} sebanyak {best}.")
        values=[2+s%19,7+(s*3)%29,12+(s*7)%37]; task=s%4
        if task==0: answer=labels[values.index(max(values))]; q="Kategori mana memiliki jumlah terbesar?"; wrong=[x for x in labels if x!=answer]
        elif task==1: answer=labels[values.index(min(values))]; q="Kategori mana memiliki jumlah terkecil?"; wrong=[x for x in labels if x!=answer]
        elif task==2: answer=sum(values); q="Berapa jumlah seluruh data?"; wrong=[answer+1,answer-1]
        else: answer=max(values)-min(values); q="Berapa selisih jumlah terbesar dan terkecil?"; wrong=[answer+1,max(0,answer-1)]
        q=f"{q} Data: apel {values[0]}, jeruk {values[1]}, mangga {values[2]}."
        return pack(q,answer,wrong,{"kategori":labels,"jumlah":values,"tugas":task},f"Diagram batang tiga kategori: {labels[0]} {values[0]}, {labels[1]} {values[1]}, {labels[2]} {values[2]}.",f"Data pada stimulus menunjukkan jawaban yang diminta adalah {answer}.")
    # Kelipatan, faktor, KPK/FPB, dan pola bilangan.
    if "lcm_gcf" in template or "multiples_factors" in template:
        a=3+s%12; b=4+(s*5)%14
        if "lcm_gcf" in template:
            nums=[a,b]
            if s%3==0: nums.append(2+(s*11)%12)
            is_lcm=(s%2==0); ans=math.lcm(*nums) if is_lcm else math.gcd(*nums); name="KPK" if is_lcm else "FPB"
            if template=="c_lcm_gcf_problems":
                return pack(f"Lampu berkedip setiap {' dan '.join(map(str,nums))} menit. Jika berkedip bersama sekarang, berapa menit lagi semuanya berkedip bersama?",ans,[ans+a,max(1,ans-b)],{"interval_menit":nums,"dicari":name},f"Garis waktu menandai selang {' dan '.join(map(str,nums))} menit.",f"Pertemuan berikutnya terjadi pada KPK dari {' dan '.join(map(str,nums))}, yaitu {ans} menit.")
            return pack(f"Tentukan {name} dari {' dan '.join(map(str,nums))}.",ans,[ans+a, max(1,ans-b)],{"bilangan":nums,"dicari":name},f"Kartu bilangan {' dan '.join(map(str,nums))} untuk dicari {name}-nya.",f"{name} dari {' dan '.join(map(str,nums))} adalah {ans}.")
        n=4+(s*7)%97; k=2+s%19
        if s%2:
            factors=[x for x in range(1,n+1) if n%x==0]; ans=factors[(s//2)%len(factors)]
            return pack(f"Manakah salah satu faktor dari {n}?",ans,[n+1,ans+1],{"bilangan":n,"faktor_benar":factors},f"Kartu bilangan {n} dan pilihan calon faktor.",f"{ans} adalah faktor dari {n} karena {n} dapat dibagi {ans} tanpa sisa.")
        ans=n*k
        return pack(f"Manakah kelipatan {n} yang ke-{k}?",ans,[ans+n,ans-n],{"bilangan":n,"urutan_kelipatan":k},f"Garis bilangan menandai kelipatan {n} sampai urutan ke-{k}.",f"Kelipatan ke-{k} adalah {n} × {k} = {ans}.")
    if "multiplicative_patterns" in template or "pattern_neighbors" in template:
        factor=2+s%4; start=(2+s%40)*factor; seq=[start*(factor**i) for i in range(4)]
        if template=="c_multiplicative_patterns" and (mode=="divide" or (mode is None and s%2)):
            seq=list(reversed(seq)); ans=seq[-1]//factor
            return pack(f"Pola mengecil {', '.join(map(str,seq))}, ... berlanjut dengan aturan yang sama. Bilangan berikutnya?",ans,[ans+1,max(1,ans-1)],{"suku":seq,"faktor":factor,"arah":"mengecil"},f"Deret bilangan {', '.join(map(str,seq))} dengan aturan pembagian berulang {factor}.",f"Setiap suku dibagi {factor}; suku berikutnya adalah {ans}.")
        if template=="c_pattern_neighbors" and mode in {"pattern_before_multiply","pattern_after_multiply","pattern_before_divide","pattern_after_divide"}:
            decreasing = mode.endswith("divide")
            if decreasing:
                seq=list(reversed(seq)); ans=seq[0]*factor if mode.startswith("pattern_before") else seq[-1]//factor
            else:
                ans=seq[0]//factor if mode.startswith("pattern_before") else seq[-1]*factor
            direction="menurun" if decreasing else "menaik"
            q=f"Pola {direction} {', '.join(map(str,seq))}. Bilangan {'sebelum suku pertama' if mode.startswith('pattern_before') else 'berikutnya'} adalah?"
            return pack(q,ans,[ans+factor,max(1,ans-factor)],{"suku":seq,"faktor":factor,"arah":"mengecil" if decreasing else "membesar"},f"Pola {direction} dengan faktor {factor}: {', '.join(map(str,seq))}.",f"Aturan pola memakai faktor {factor}; nilai yang diminta adalah {ans}.")
        if "pattern_neighbors" in template and mode is None and s%2:
            ans=seq[0]//factor; q=f"Pola {', '.join(map(str,seq))}. Bilangan sebelum suku pertama adalah?"
        else:
            ans=seq[-1]*factor; q=f"Pola {', '.join(map(str,seq))}, ... berlanjut dengan aturan yang sama. Bilangan berikutnya?"
        return pack(q,ans,[ans+factor, max(0,ans-factor)],{"suku":seq,"faktor":factor},f"Deret bilangan {', '.join(map(str,seq))} dengan aturan perkalian berulang.",f"Aturan pola mengalikan atau membagi setiap suku dengan {factor}; suku yang diminta adalah {ans}.")
    if mode=="picture_patterns":
        shapes=["lingkaran","segitiga","persegi","bintang","belah ketupat"]
        blocks=[p for size in (2,3,4) for p in itertools.permutations(shapes,size)]
        block=blocks[s%len(blocks)]; seq=[block[i%len(block)] for i in range(4)]; ans=block[4%len(block)]
        wrong=[x for x in shapes if x!=ans][:2]
        return pack(f"Pola gambar {', '.join(seq)}, ___. Bentuk berikutnya adalah?",ans,wrong,{"urutan_gambar":seq,"aturan":f"urutan berulang setiap {len(block)} bentuk","pola_dasar":list(block)},f"Urutan gambar: {', '.join(seq)}, lalu satu ruang kosong untuk bentuk berikutnya; pola dasar {', '.join(block)}.",f"Pola dasar {', '.join(block)} berulang setiap {len(block)} bentuk; setelah {seq[-1]} muncul {ans}.")
    # Default arithmetic for patterns and one-step reasoning.
    a=10+(s*17)%80; step=2+(s%9); seq=[a+i*step for i in range(4)]; ans=seq[-1]+step
    return pack(f"Pola bilangan {', '.join(map(str,seq))}, ... berlanjut dengan aturan yang sama. Bilangan berikutnya?",ans,[ans+step,ans-step],{"suku":seq,"langkah":step},f"Deret bilangan {', '.join(map(str,seq))} dengan satu ruang untuk suku berikutnya.",f"Setiap suku bertambah {step}; suku berikutnya adalah {ans}.")


def build_all():
    source, statements = read_source()
    old_b = json.loads((BGEN / "config.json").read_text(encoding="utf-8"))
    b_catalog = json.loads((BGEN / "tp_fase_b.json").read_text(encoding="utf-8"))
    b_items = {i["tp_id"]: i for i in b_catalog["items"]}
    b_specs = []
    # Preserve all five audited, published indicators and add the unrepresented competencies.
    for tp, item in b_items.items():
        for d in item.get("derivations", []):
            if d.get("indicator_id") in BASELINE_EXISTING_IDS:
                b_specs.append((tp,d["km_id"],d["indicator_id"],item["soal_type"],"existing",None,None))
    for tp,km,ind,st,mode,km_text,ind_text in EXTRA_B:
        b_specs.append((tp,km,ind,st,"new",km_text,ind_text))
    for tp,item in b_items.items():
        if not item.get("derivations"):
            km=f"KM-{tp.removeprefix('TP-')}-01"; ind=f"IDR-{tp.removeprefix('TP-')}-KM01-I01"
            b_specs.append((tp,km,ind,item["soal_type"],"new",None,None))
    # Some catalog rows already have an identity but no config; create it.
    configured={s[2] for s in b_specs}
    for tp,item in b_items.items():
        if not any(s[0]==tp for s in b_specs):
            km=f"KM-{tp.removeprefix('TP-')}-01"; ind=f"IDR-{tp.removeprefix('TP-')}-KM01-I01"
            b_specs.append((tp,km,ind,item["soal_type"],"new",None,None))
    # Fase C has one composite micro-competency per TP; four task sets vary item forms.
    c_specs=[]
    for tp in sorted(x for x in source if x.startswith("TP-MTK-C-")):
        label=tp.split("-")[-1]; st=C_TYPES[label]; km=f"KM-{tp.removeprefix('TP-')}-01"; ind=f"IDR-{tp.removeprefix('TP-')}-KM01-I01"
        c_specs.append((tp,km,ind,st,"new",None,None))
    if len(b_specs)!=24 or len(c_specs)!=38:
        raise ValueError(f"Rancangan indikator berubah: B={len(b_specs)}, C={len(c_specs)}")

    def compile_specs(specs, phase):
        config = json.loads(json.dumps(old_b if phase=="B" else old_b))
        config["phase"]=phase; config["kelas_fase"]=[3,4] if phase=="B" else [5,6]
        config["catalog_path"]=f"tp_fase_{phase.lower()}.json"; config["indicators"]={} if phase=="C" else dict(old_b["indicators"])
        catalog = b_catalog if phase=="B" else {"fase":"C","source_document":"hierarki_CP_ATP_TP_KM_Indikator.md","status":"TURUNAN_FASE_C_DIBENTUK_DARI_BASELINE_MAIN","items":[]}
        item_by_tp={x["tp_id"]:x for x in catalog["items"]}
        for tp,km,ind,st,status,km_text,ind_text in specs:
            meta=source[tp]; label=tp.split("-")[-1]
            item=item_by_tp.get(tp)
            if item is None:
                item={"tp_id":tp,"atp_id":meta["atp_id"],"tp_rumusan":statements[tp],"kelas":meta["kelas"],"cp_id":meta["cp_id"],"soal_type":st,"derivations":[]}; catalog["items"].append(item); item_by_tp[tp]=item
            item.setdefault("atp_id",meta["atp_id"]); item.setdefault("tp_rumusan",statements[tp])
            if item.get("soal_type") != st: raise ValueError(f"Template TP berubah: {tp}")
            item.setdefault("derivations",[])
            if not any(x.get("indicator_id")==ind for x in item["derivations"]): item["derivations"].append({"km_id":km,"indicator_id":ind,"status":"AUDITED_BASELINE" if status=="existing" else "NEEDS_CLAUDE_AUDIT"})
            if status=="existing":
                config["indicators"][ind].setdefault("atp_id",meta["atp_id"]); config["indicators"][ind].setdefault("tp_rumusan",statements[tp])
                continue
            title,focus=(__import__("phase_b_templates" if phase=="B" else "phase_c_templates").TEMPLATES[st])
            if km_text is None: km_text=f"Murid mampu {focus} sesuai batas dan konteks yang dinyatakan pada TP."
            if ind_text is None: ind_text=f"Diberi stimulus visual yang memuat informasi relevan, murid {focus} dengan tepat."
            variant_mode=next((x[4] for x in EXTRA_B if x[2]==ind),None)
            seedbase=int(hashlib.sha256(ind.encode()).hexdigest()[:8],16)%50000
            kinds={}
            for ki,kind in enumerate(KINDS):
                variants=[]
                for n in range(10): variants.append(spec_for(st,seedbase+ki*10+n,variant_mode))
                kinds[kind]={"template_variants":variants}
            config["indicators"][ind]={"atp_id":meta["atp_id"],"tp_id":tp,"tp_rumusan":statements[tp],"km_id":km,"cp_id":meta["cp_id"],"kelas":meta["kelas"],"soal_type":st,"penilaian":"Otomatis","jenis_stimulus":"Gambar","km_rumusan":km_text,"indikator_rumusan":ind_text,
                "kategori_per_jenis":{k:["II"]*10 for k in KINDS},"jenis_params":kinds}
        catalog["items"].sort(key=lambda x:x["tp_id"])
        catalog["active_batch"]={"source_main_sha":"9ac31ede8861aef8e6696ca8d3ec27372e6abf9f","indicator_ids":[x[2] for x in specs if x[4]!="existing"],"question_count":sum(40 for x in specs if x[4]!="existing"),"status":"GENERATED_PENDING_INTERNAL_AND_CLAUDE_AUDIT"}
        return config,catalog

    b_config,b_cat=compile_specs(b_specs,"B"); c_config,c_cat=compile_specs(c_specs,"C")
    (BGEN/"config.json").write_text(json.dumps(b_config,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (BGEN/"tp_fase_b.json").write_text(json.dumps(b_cat,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (CGEN/"config.json").write_text(json.dumps(c_config,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (CGEN/"tp_fase_c.json").write_text(json.dumps(c_cat,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (CGEN/"registry.json").write_text("{}\n",encoding="utf-8")
    manifest={"source_main_sha":"9ac31ede8861aef8e6696ca8d3ec27372e6abf9f","status":"INTERNAL_AUDIT_PENDING","summary":{"TP_B":19,"TP_C":38,"KM_B":24,"KM_C":38,"indicator_total":62,"existing_audited_indicators":5,"new_indicators":57,"questions_new":2280,"questions_existing":200,"questions_total":2480},"indicators":[]}
    for phase,specs in (("B",b_specs),("C",c_specs)):
        for tp,km,ind,st,status,km_text,ind_text in specs:
            meta=source[tp]; title,focus=(__import__("phase_b_templates" if phase=="B" else "phase_c_templates").TEMPLATES[st])
            cfg=b_config if phase=="B" else c_config
            actual=cfg["indicators"].get(ind,{})
            row={"fase":phase,"cp_id":meta["cp_id"],"atp_id":meta["atp_id"],"kelas":meta["kelas"],"tp_id":tp,"tp_rumusan":statements[tp],"km_id":km,"km_rumusan":actual.get("km_rumusan",km_text or f"Murid mampu {focus} sesuai batas dan konteks yang dinyatakan pada TP."),"indicator_id":ind,"indicator_rumusan":actual.get("indikator_rumusan",ind_text or f"Diberi stimulus visual yang memuat informasi relevan, murid {focus} dengan tepat."),"soal_type":st,"questions_expected":40,"status":"BASELINE_AUDITED_UNCHANGED" if status=="existing" else "PERLU_DIAUDIT_CLAUDE"}
            if status=="existing": manifest.setdefault("baseline_indicators",[]).append(row)
            else: manifest["indicators"].append(row)
    all_specs=[("B",x) for x in b_specs]+[("C",x) for x in c_specs]
    manifest["all_question_ids"]=[f"{ind.replace('IDR-','SOA-',1)}-{kind}-{num:02d}" for phase,(tp,km,ind,st,status,km_text,ind_text) in all_specs for kind in KINDS for num in range(1,11)]
    map_lines=["# Peta cakupan produksi Matematika Fase B dan C","",f"Baseline: `main` `9ac31ede8861aef8e6696ca8d3ec27372e6abf9f`.","Sumber CP/ATP/TP: `hierarki_CP_ATP_TP_KM_Indikator.md`. Jalur identitas setiap baris adalah CP → ATP → TP → KM → indikator → 40 soal.","","## Ringkasan","","- 57 TP tercakup: 19 Fase B dan 38 Fase C.","- 62 indikator: 24 Fase B (5 baseline dipertahankan, 19 baru) dan 38 Fase C (baru).","- 2.280 soal baru; 200 soal baseline Fase B tidak diubah; cakupan keseluruhan 2.480 soal.","- Indikator multi-keterampilan memakai satu KM/indikator per TP dan variasi bentuk soal di dalam 40 butir; Claude diminta memeriksa keterwakilan seluruh kata kerja TP.","","## Peta setiap TP dan turunannya","","| Fase | CP | ATP | Kelas | TP | Rumusan TP | KM | Rumusan KM | Indikator | Rumusan indikator | Status | Soal |","|---|---|---|---:|---|---|---|---|---|---|---|---:|"]
    for phase,specs in (("B",b_specs),("C",c_specs)):
        cfg=b_config if phase=="B" else c_config
        for tp,km,ind,st,status,km_text,ind_text in specs:
            meta=source[tp]; c=cfg["indicators"].get(ind,{})
            kr=c.get("km_rumusan",km_text or f"Murid mampu {__import__('phase_b_templates' if phase=='B' else 'phase_c_templates').TEMPLATES[st][1]} sesuai batas dan konteks yang dinyatakan pada TP.")
            ir=c.get("indikator_rumusan",ind_text or f"Diberi stimulus visual yang memuat informasi relevan, murid {__import__('phase_b_templates' if phase=='B' else 'phase_c_templates').TEMPLATES[st][1]} dengan tepat.")
            tp_text=statements[tp].replace("|","/"); kr=kr.replace("|","/"); ir=ir.replace("|","/")
            row_status="BASELINE DIAUDIT; TIDAK DIUBAH" if status=="existing" else "SOAL DIBENTUK; MENUNGGU AUDIT CLAUDE"
            map_lines.append(f"| {phase} | `{meta['cp_id']}` | `{meta['atp_id']}` | {meta['kelas']} | `{tp}` | {tp_text} | `{km}` | {kr} | `{ind}` | {ir} | {row_status} | 40 |")
    (ROOT/"fase_bc_peta_cakupan.md").write_text("\n".join(map_lines)+"\n",encoding="utf-8")
    (ROOT/"fase_bc_production_manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("Compiled B indicators:",len(b_specs),"new:",sum(x[4]!="existing" for x in b_specs))
    print("Compiled C indicators:",len(c_specs),"new:",len(c_specs))
    print("Question variants:",manifest["summary"]["questions_new"])


if __name__=="__main__": build_all()
