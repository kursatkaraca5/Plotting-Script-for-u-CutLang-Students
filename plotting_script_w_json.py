"""
Plotting script for u-CutLang students.

Reads inputs from JSON and produces plots/tables.
"""


import ROOT
import optparse
import os
import json

print("🚀 Plotting script çalıştırıldı!")

ROOT.gROOT.SetStyle("ATLAS")
ROOT.gROOT.ForceStyle()

CONFIG_FILE = "analysis_config.json"

# --- Argümanlar ---
parser = optparse.OptionParser()
parser.add_option('-a', '--analysis', dest='analysis_name', help='Analysis name')
parser.add_option('-m', '--max', dest='max_range', type=float, help='Max Y-axis value for the plot.')
parser.add_option('-H', '--histogram', dest='hist_name', help='Histogram name.')
parser.add_option('-r', '--region', dest='region_name', help='Region name.')
parser.add_option('-l', '--log', dest='scale_log', action="store_true", help="Enable log scale for Y-axis.")
(options, args) = parser.parse_args()

analysis_name = options.analysis_name
hist_name = options.hist_name
region_name = options.region_name
max_range = options.max_range
scale_log_flag = options.scale_log

print(f"📌 Parametreler -> Analysis: {analysis_name}, Region: {region_name}, Histogram: {hist_name}, Max: {max_range}, LogFlag: {scale_log_flag}")

# --- Built-in Config Defaults ---
ANALYSIS_FILES = {
    "Zboosted": ("histoOut-dataall.root", ["histoOut-stop.root", "histoOut-V.root", "histoOut-diboson.root", "histoOut-ttbar.root"]),
    "HZZ": ("data.root", ["Higgs.root", "V.root", "Z_Z.root"]),
    "Zboson": ("data.root", ["zjets.root", "wjets.root", "mc_single_top.root", "ttbar.root", "diboson.root"]),
    "Wboson": ("histoOut-dataall.root", ["histoOut-stopall.root", "histoOut-dibosonall.root", "histoOut-Zll.root", "histoOut-ttbar.root", "histoOut-wjetsall.root"]),
    "Singletop": ("histoOut-dataall.root", ["histoOut-stop_t.root", "histoOut-ZVV.root", "histoOut-tWtb.root", "histoOut-wjetsall.root"]),
    "ZZdiboson": ("data.root", ["topV.root", "WWZ.root", "Z_Z.root"]),
    "WZ": ("data.root", ["V.root", "VV.root", "top.root", "WZ.root"]),
    "ttbar": ("data.root", ["histoOut-diboson.root", "histoOut-stop.root", "histoOut-V.root", "histoOut-ttbar.root"]),
    "SUSY": ("data.root", ["diboson.root", "W.root", "Z.root", "ttbar.root", "stop.root", "susy-signal.root"]),
    "HWW": ("data.root", ["higgs.root", "ttbar.root", "diboson.root", "V.root", "stop.root"]),
    "Ztau": ("data.root", ["topV.root", "W.root", "Z.root", "Ztau.root"])
}

ANALYSIS_COLORS = {
    "Zboosted": [ROOT.kBlue, ROOT.kGreen, ROOT.kOrange, ROOT.kPink],
    "HZZ": [ROOT.kAzure, ROOT.kMagenta, ROOT.kCyan],
    "Zboson": [ROOT.kYellow, ROOT.kRed-7, ROOT.kBlue-6, ROOT.kGreen-5, ROOT.kOrange-2],
    "Wboson": [ROOT.kOrange+2, ROOT.kBlue+2, ROOT.kMagenta+2, ROOT.kTeal-3, ROOT.kCyan-6],
    "Singletop": [ROOT.kGray+1, ROOT.kPink-7, ROOT.kOrange-2, ROOT.kSpring-3],
    "ZZdiboson": [ROOT.kRed-7, ROOT.kGreen-3, ROOT.kBlue-6],
    "WZ": [ROOT.kYellow-3, ROOT.kMagenta-3, ROOT.kCyan-3, ROOT.kPink+3],
    "ttbar": [ROOT.kRed-10, ROOT.kBlue-10, ROOT.kGreen-10, ROOT.kOrange-10],
    "SUSY": [ROOT.kBlue+1, ROOT.kViolet+1, ROOT.kCyan+1, ROOT.kTeal+1, ROOT.kSpring+1],
    "HWW": [ROOT.kGray, ROOT.kYellow, ROOT.kPink, ROOT.kRed, ROOT.kBlue],
    "Ztau": [ROOT.kGreen, ROOT.kViolet, ROOT.kMagenta, ROOT.kCyan]
}

ANALYSIS_STACK_ORDER = {
    "Zboosted": ["Diboson", "Single top", "V + jets", "ttbar"],
    "HZZ": ["Others", "ZZ", "Higgs"],
    "Zboson": ["W + jets", "Single top", "ttbar", "Diboson", "Z → ll"],
    "Wboson": ["Single top", "ttbar", "Diboson", "Z + jets", "W + jets"],
    "Singletop": ["Diboson", "W + jets", "ttbar", "tq"],
    "ZZdiboson": ["Other", "WW, WZ", "ZZ"],
    "WZ": ["Other", "V", "VV", "WZ"],
    "ttbar": ["Diboson", "Single top", "V + jets", "ttbar"],
    "SUSY": ["W + jets", "Single top", "ttbar", "Diboson", "Z + jets"],
    "HWW": ["Single top", "ttbar", "V + jets", "Diboson", "Higgs"],
    "Ztau": ["Other", "W + jets", "Z → ll", "Z → ττ"]
}

ANALYSIS_LABELS = {
    "HZZ": {"Higgs": "Higgs", "V": "Others", "Z_Z": "ZZ"},
    "HWW": {"stop": "Single top", "ttbar": "ttbar", "V": "V + jets", "diboson": "Diboson", "higgs": "Higgs"},
    "Zboosted": {"diboson": "Diboson", "stop": "Single top", "V": "V + jets", "ttbar": "ttbar"},
    "Zboson": {"wjets": "W + jets", "mc_single_top": "Single top", "ttbar": "ttbar", "diboson": "Diboson", "zjets": "Z → ll"},
    "Wboson": {"stopall": "Single top", "ttbar": "ttbar", "dibosonall": "Diboson", "Zll": "Z + jets", "wjetsall": "W + jets"},
    "Singletop": {"ZVV": "Diboson", "wjetsall": "W + jets", "tWtb": "ttbar", "stop_t": "tq"},
    "ZZdiboson": {"topV": "Other", "WWZ": "WW, WZ", "Z_Z": "ZZ"},
    "WZ": {"top": "Other", "V": "V", "VV": "VV", "WZ": "WZ"},
    "ttbar": {"diboson": "Diboson", "stop": "Single top", "V": "V + jets", "ttbar": "ttbar"},
    "SUSY": {"W": "W + jets", "stop": "Single top", "ttbar": "ttbar", "diboson": "Diboson", "Z": "Z + jets"},
    "Ztau": {"topV": "Other", "W": "W + jets", "Z": "Z → ll", "Ztau": "Z → ττ"}
}

ANALYSIS_SCALE_FACTORS = {
    "HZZ": {"ZZ": 1.3},
    "HWW": {"Diboson": 1.3}
}

# --- JSON konfig yükle/kaydet ---
def load_external_config():
    if not os.path.exists(CONFIG_FILE):
        return
    try:
        with open(CONFIG_FILE, "r") as f:
            cfg = json.load(f)
        # Beklenen anahtarlar varsa update et
        for key, target in [
            ("ANALYSIS_FILES", ANALYSIS_FILES),
            ("ANALYSIS_COLORS", ANALYSIS_COLORS),
            ("ANALYSIS_STACK_ORDER", ANALYSIS_STACK_ORDER),
            ("ANALYSIS_LABELS", ANALYSIS_LABELS),
            ("ANALYSIS_SCALE_FACTORS", ANALYSIS_SCALE_FACTORS),
        ]:
            if key in cfg and isinstance(cfg[key], dict):
                target.update(cfg[key])
        print(f"🧩 Harici konfig yüklendi: {CONFIG_FILE}")
    except Exception as e:
        print(f"⚠️ Konfig okunamadı ({CONFIG_FILE}): {e}")

def save_external_config():
    try:
        payload = {
            "ANALYSIS_FILES": ANALYSIS_FILES,
            "ANALYSIS_COLORS": ANALYSIS_COLORS,
            "ANALYSIS_STACK_ORDER": ANALYSIS_STACK_ORDER,
            "ANALYSIS_LABELS": ANALYSIS_LABELS,
            "ANALYSIS_SCALE_FACTORS": ANALYSIS_SCALE_FACTORS,
        }
        with open(CONFIG_FILE, "w") as f:
            json.dump(payload, f, indent=2)
        print(f"💾 Konfig kaydedildi: {CONFIG_FILE}")
    except Exception as e:
        print(f"⚠️ Konfig kaydedilemedi: {e}")

load_external_config()

# --- Tanımsız analiz için interaktif kurulum ---
def ensure_analysis_defined(name: str):
    if name in ANALYSIS_FILES:
        return
    print(f"⚠️ '{name}' analizi tanımlı değil, manuel kurulum...")
    data_file = input("  ➤ DATA ROOT dosyası (ör: data.root): ").strip()
    mc_files_raw = input("  ➤ MC ROOT dosyaları (virgülle ayır, ör: a.root,b.root): ").strip()
    mc_files = [s.strip() for s in mc_files_raw.split(",") if s.strip()]
    if not data_file or not mc_files:
        raise RuntimeError("Analiz tanımı için DATA ve en az bir MC dosyası gerekli.")

    # Otomatik renk paleti (uzun listeden döngü)
    auto_palette = [
        int(ROOT.kBlue+1), int(ROOT.kRed-4), int(ROOT.kGreen+2), int(ROOT.kOrange-2),
        int(ROOT.kMagenta-3), int(ROOT.kCyan+1), int(ROOT.kTeal+1), int(ROOT.kSpring+1),
        int(ROOT.kAzure+6), int(ROOT.kViolet+6)
    ]
    ANALYSIS_FILES[name] = (data_file, mc_files)
    ANALYSIS_COLORS[name] = [auto_palette[i % len(auto_palette)] for i in range(len(mc_files))]

    # Label eşleşmeleri: dosya adına göre
    labels_map = {}
    for f in mc_files:
        base = os.path.splitext(os.path.basename(f))[0].replace("histoOut-", "")
        labels_map[base] = base  # kullanıcı sonra isterse JSON'da sadeleştirir
    ANALYSIS_LABELS[name] = labels_map

    # Stack sırayı sor; boş bırakılırsa dosya sırası
    print("  ➤ İsteğe bağlı: stack sırasını isimlerle gir (virgülle). Boş geçersen dosya sırası kullanılır.")
    print("    Örn mevcut isimler:", ", ".join(labels_map.values()))
    order_raw = input("    Stack sırası: ").strip()
    if order_raw:
        order = [s.strip() for s in order_raw.split(",") if s.strip()]
    else:
        order = list(labels_map.values())
    ANALYSIS_STACK_ORDER[name] = order

    # İsteğe bağlı: scale faktörleri (hepsine 1.0 default)
    ANALYSIS_SCALE_FACTORS.setdefault(name, {})

    save_external_config()
    print(f"✅ '{name}' analizi eklendi ve kaydedildi.\n")

# Kullanıcı tanımlı analiz kontrolü
ensure_analysis_defined(analysis_name)

# --- IO yardımcıları ---
def get_hist_from_root(file_name, region_name, hist_name):
    root_file = ROOT.TFile.Open(file_name, "READ")
    if not root_file or root_file.IsZombie():
        print(f"❌ Dosya açılamadı: {file_name}")
        return None
    obj_path = f"{region_name}/{hist_name}"
    hist = root_file.Get(obj_path)
    if hist and isinstance(hist, ROOT.TH1):
        cloned_hist = hist.Clone()
        cloned_hist.SetDirectory(0)
        root_file.Close()
        print(f"📦 {file_name} → {obj_path} → Clone → Detach → Close")
        return cloned_hist
    else:
        print(f"❌ Histogram bulunamadı: {obj_path}")
        root_file.Close()
        return None

def get_cutflow_from_root(file_name, region_name):
    root_file = ROOT.TFile.Open(file_name, "READ")
    if not root_file or root_file.IsZombie():
        return None
    obj_path = f"{region_name}/cutflow"
    h = root_file.Get(obj_path)
    if h and isinstance(h, ROOT.TH1):
        c = h.Clone()
        c.SetDirectory(0)
        root_file.Close()
        return c
    root_file.Close()
    return None

# --- Histogram tamiri (sadece overflow) ---
def fix_overflow(hist):
    if not hist:
        return None
    nbins = hist.GetNbinsX()
    overflow_val = hist.GetBinContent(nbins + 1)
    overflow_err = hist.GetBinError(nbins + 1)
    last_val = hist.GetBinContent(nbins)
    last_err = hist.GetBinError(nbins)
    hist.SetBinContent(nbins, last_val + overflow_val)
    hist.SetBinError(nbins, (last_err**2 + overflow_err**2) ** 0.5)
    return hist

# --- Cutflow yazdırma ---
def print_cutflow_table(analysis_name, region_name):
    data_file, mc_files = ANALYSIS_FILES.get(analysis_name, (None, []))
    if not data_file:
        return
    data_cf = get_cutflow_from_root(data_file, region_name)
    mc_entries = []
    for mc_file in mc_files:
        cf = get_cutflow_from_root(mc_file, region_name)
        if not cf:
            continue
        base = os.path.splitext(os.path.basename(mc_file))[0].replace("histoOut-", "")
        label = ANALYSIS_LABELS.get(analysis_name, {}).get(base, base)
        mc_entries.append((label, cf))

    if not data_cf and not mc_entries:
        print("⚠️ Cutflow bulunamadı.")
        return

    headers = ["Cut Name"]
    if data_cf:
        headers.append("DATA")
    headers.extend([lab for lab, _ in mc_entries])

    print("\n" + "%80s" % "%%%%%%%%%%%%% Cutflows for the analysis samples %%%%%%%%%%")
    print(" | ".join(f"{h:<20}" for h in headers))
    print("-" * (24 * len(headers)))

    ref = data_cf if data_cf else mc_entries[0][1]
    nb = ref.GetNbinsX()

    for i in range(1, nb + 1):
        cutname = ref.GetXaxis().GetBinLabel(i)
        if cutname and "Histo" in cutname:
            continue
        if not cutname:
            cutname = f"bin {i}"
        row = [f"{cutname:<20}"]

        if data_cf:
            v = data_cf.GetBinContent(i); e = data_cf.GetBinError(i)
            row.append(f"{v:.2e} ± {e:.2e}")

        for _, cf in mc_entries:
            v = cf.GetBinContent(i); e = cf.GetBinError(i)
            row.append(f"{v:.2e} ± {e:.2e}")

        print(" | ".join(f"{cell:<20}" for cell in row))

    print("\n" + f"{region_name} Region Final Yields:")
    if data_cf:
        dv = data_cf.Integral()
        print(f"Data:        {dv:.2f} +- {dv**0.5:.2f}")
    for lab, cf in mc_entries:
        tot_err_sq = sum(cf.GetBinError(b) ** 2 for b in range(1, cf.GetNbinsX() + 1))
        print(f"{lab}: {cf.Integral():.2f} +- {tot_err_sq**0.5:.2f}")

# --- Çizim ---
def plot_histogram(region_name, hist_name, max_range, scale_log_flag):
    data_file, mc_files = ANALYSIS_FILES.get(analysis_name, (None, []))
    color_palette = ANALYSIS_COLORS.get(analysis_name, [ROOT.kBlue, ROOT.kRed, ROOT.kGreen])

    data_hist = get_hist_from_root(data_file, region_name, hist_name)
    mc_hists = [get_hist_from_root(f, region_name, hist_name) for f in mc_files]

    if not data_hist:
        print("❌ Veri histogramı bulunamadı!")
        return
    if all(h is None for h in mc_hists):
        print("❌ MC histogramları bulunamadı!")
        return

    data_hist = fix_overflow(data_hist)

    mc_hist_data = []
    for mc_file, h in zip(mc_files, mc_hists):
        if not h:
            continue
        h = fix_overflow(h)
        base = os.path.splitext(os.path.basename(mc_file))[0].replace("histoOut-", "")
        mapped = ANALYSIS_LABELS.get(analysis_name, {}).get(base, base)
        mc_hist_data.append((h, mapped))

    # Sıralama (tanımlı sıraya göre)
    order = ANALYSIS_STACK_ORDER.get(analysis_name)
    if order:
        mc_hist_data.sort(key=lambda x: order.index(x[1]) if x[1] in order else len(order))

    # Canvas & pads
    c1 = ROOT.TCanvas("c1", "stack plot", 100, 100, 800, 700)
    stack_pad = ROOT.TPad("stack_pad", "stack_pad", 0, 0.30, 1, 1)
    ratio_pad = ROOT.TPad("ratio_pad", "ratio_pad", 0, 0.0, 1, 0.30)
    stack_pad.SetBottomMargin(0.014)
    stack_pad.SetTopMargin(0.05)
    stack_pad.SetFrameBorderMode(0)
    stack_pad.Draw()
    ratio_pad.SetTopMargin(0.05)
    ratio_pad.SetBottomMargin(0.4)
    ratio_pad.SetFrameBorderMode(0)
    ratio_pad.SetGridy()
    ratio_pad.SetTicky(True)
    ratio_pad.Draw()

    # Üst pad
    stack_pad.cd()
    hs = ROOT.THStack("hs", f"{analysis_name} Analysis: {hist_name}")

    mc_stack = None
    for i, (h, name) in enumerate(mc_hist_data):
        scale_factor = ANALYSIS_SCALE_FACTORS.get(analysis_name, {}).get(name, 1.0)
        h.Scale(scale_factor)
        h.SetFillColor(color_palette[i % len(color_palette)])
        h.SetLineColor(ROOT.kBlack)
        hs.Add(h)
        if mc_stack is None:
            mc_stack = h.Clone()
        else:
            mc_stack.Add(h)

    # Eski min/log kuralları:
    force_log_rule = (
        analysis_name == "Zboson" or
        analysis_name == "SUSY" or
        (analysis_name == "ttbar" and hist_name != "hist_Topmass")
    )
    if force_log_rule:
        hs.SetMinimum(1e-1)
    else:
        hs.SetMinimum(0)

    if max_range is not None:
        hs.SetMaximum(max_range)

    hs.Draw("hist")

    # Üst pad eksenleri: eski script ile birebir
    hs.GetYaxis().SetLabelSize(0.03)
    hs.GetXaxis().SetLabelSize(0)
    hs.GetXaxis().SetTitleSize(0)

    # Data stilleri
    data_hist.SetLineColor(ROOT.kBlack)
    data_hist.SetMarkerStyle(20)
    data_hist.Draw("e,same")

    # Legend (sadece isimler)
    leg = ROOT.TLegend(0.65, 0.70, 0.90, 0.85)
    leg.SetBorderSize(0)
    leg.SetFillStyle(0)
    leg.SetNColumns(2)
    leg.SetTextSize(0.025)
    leg.AddEntry(data_hist, "DATA", "p")
    for h, name in mc_hist_data:
        leg.AddEntry(h, name, "f")
    leg.Draw("same")

    # Sol üst ATLAS yazıları
    atlas = ROOT.TLatex(); atlas.SetNDC(); atlas.SetTextSize(0.03)
    edu   = ROOT.TLatex(); edu.SetNDC();   edu.SetTextSize(0.03)
    sqrts = ROOT.TLatex(); sqrts.SetNDC(); sqrts.SetTextSize(0.03)
    atlas.DrawLatex(0.20, 0.85, "#it{#bf{ATLAS}} Open Data")
    edu.DrawLatex(0.20, 0.80, "for education")
    sqrts.DrawLatex(0.20, 0.75, "#sqrt{s} = 13 TeV, 10 fb^{-1}")

    # LogY
    if (scale_log_flag or force_log_rule) and mc_stack and mc_stack.GetMinimum() > 0:
        stack_pad.SetLogy(1)

    # Ratio pad
    ratio_pad.cd()
    ratio = data_hist.Clone("ratio")
    ratio.Divide(mc_stack)
    ratio.SetStats(0)
    ratio.GetYaxis().SetRangeUser(0., 2.)
    ratio.SetTitle("")
    # X-title
    x_title = data_hist.GetXaxis().GetTitle() or hist_name
    if analysis_name == "Zboson":
        ratio.GetXaxis().SetTitle("m_{ee} [GeV]")
    else:
        ratio.GetXaxis().SetTitle(x_title)
    # Eksen stilleri (eski ile aynı)
    ratio.SetMarkerStyle(20)
    ratio.SetMarkerSize(1)
    ratio.GetYaxis().SetNdivisions(504, False)
    ratio.GetXaxis().SetLabelSize(0.09)
    ratio.GetXaxis().SetLabelOffset(0.01)
    ratio.GetYaxis().SetLabelSize(0.06)
    ratio.GetYaxis().SetLabelOffset(0.01)
    ratio.GetXaxis().SetTitleSize(0.10)
    ratio.GetYaxis().SetTitle("Data/MC")
    ratio.GetYaxis().SetTitleSize(0.12)
    ratio.GetYaxis().SetTitleOffset(0.25)
    ratio.Draw("e")

    # Ratio 1 çizgisi
    x_min = ratio.GetXaxis().GetXmin()
    x_max = ratio.GetXaxis().GetXmax()
    line = ROOT.TLine(x_min, 1.0, x_max, 1.0)
    line.SetLineColor(ROOT.kBlack)
    line.SetLineStyle(1)
    line.Draw("same")

    # Çıktı
    c1.Print(f"{analysis_name}_{region_name}_{hist_name}.pdf")

    # Terminale cutflow tablosu
    print_cutflow_table(analysis_name, region_name)

# --- main ---
if __name__ == "__main__":
    try:
        plot_histogram(region_name, hist_name, max_range, scale_log_flag)
    except Exception as e:
        print(f"❌ HATA: {e}")

