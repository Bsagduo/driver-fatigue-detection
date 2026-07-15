/** @jsxRuntime automatic */
/** @jsxImportSource @oai/artifact-tool/presentation-jsx */

const {
  Presentation,
  PresentationFile,
  row,
  column,
  grid,
  layers,
  panel,
  text,
  shape,
  chart,
  rule,
  fill,
  fixed,
  hug,
  wrap,
  grow,
  fr,
} = await import("@oai/artifact-tool");

const fs = await import("node:fs/promises");
const path = await import("node:path");

const cwd = nodeRepl.cwd;
const outDir = path.join(cwd, "reports");
const previewDir = path.join(outDir, "pptx_previews");
await fs.mkdir(previewDir, { recursive: true });

const pptxPath = path.join(outDir, "ai_dikkat_takip_sunumu.pptx");
const W = 1920;
const H = 1080;

const C = {
  ink: "#111827",
  muted: "#526071",
  bg: "#F6F8FA",
  blue: "#2563EB",
  teal: "#0F766E",
  green: "#16A34A",
  amber: "#D97706",
  red: "#DC2626",
  line: "#D7DEE8",
  dark: "#0B1220",
  cyan: "#38BDF8",
};

const pres = Presentation.create({ slideSize: { width: W, height: H } });

function style(size, color = C.ink, bold = false) {
  return { fontSize: size, color, bold, fontFace: "Aptos" };
}

function tx(value, opts = {}) {
  return text(value, {
    width: opts.width ?? fill,
    height: opts.height ?? hug,
    name: opts.name,
    style: opts.style ?? style(30),
    columnSpan: opts.columnSpan,
    rowSpan: opts.rowSpan,
  });
}

function chip(label, color = C.blue) {
  return panel(
    {
      width: hug,
      height: hug,
      padding: { x: 20, y: 10 },
      fill: color,
      borderRadius: "rounded-full",
    },
    tx(label, { style: style(20, "#FFFFFF", true), width: hug }),
  );
}

function slideBase(bg = C.bg) {
  const s = pres.slides.add();
  s.background.fill = bg;
  return s;
}

function compose(slide, body) {
  slide.compose(body, {
    frame: { left: 0, top: 0, width: W, height: H },
    baseUnit: 8,
  });
}

function titleStack(title, subtitle, accent = C.blue) {
  return column({ width: fill, height: hug, gap: 18 }, [
    rule({ width: fixed(160), stroke: accent, weight: 6 }),
    tx(title, { style: style(58, C.ink, true), width: wrap(1320) }),
    subtitle
      ? tx(subtitle, { style: style(27, C.muted), width: wrap(1300) })
      : null,
  ].filter(Boolean));
}

function footer(page) {
  return row({ width: fill, height: hug, align: "center" }, [
    tx("AI Destekli Gerçek Zamanlı Dikkat Takip ve Analiz Sistemi", {
      style: style(15, "#7A8797"),
      width: fill,
    }),
    tx(String(page).padStart(2, "0"), {
      style: style(15, "#7A8797", true),
      width: hug,
    }),
  ]);
}

function bulletLine(label, body, color = C.blue) {
  return row({ width: fill, height: hug, gap: 18, align: "start" }, [
    shape({ width: fixed(14), height: fixed(14), fill: color }),
    column({ width: fill, height: hug, gap: 6 }, [
      tx(label, { style: style(29, C.ink, true) }),
      tx(body, { style: style(23, C.muted), width: wrap(980) }),
    ]),
  ]);
}

function sectionNumber(num, label, color = C.blue) {
  return column({ width: fixed(180), height: hug, gap: 8, align: "center" }, [
    tx(num, { style: style(64, color, true), width: hug }),
    tx(label, { style: style(18, C.muted, true), width: wrap(170) }),
  ]);
}

{
  const s = slideBase(C.dark);
  compose(
    s,
    layers({ width: fill, height: fill }, [
      shape({ width: fill, height: fill, fill: C.dark }),
      grid(
        {
          width: fill,
          height: fill,
          columns: [fr(1.1), fr(0.9)],
          padding: { x: 96, y: 82 },
          columnGap: 64,
        },
        [
          column({ width: fill, height: fill, justify: "center", gap: 28 }, [
            rule({ width: fixed(220), stroke: C.cyan, weight: 7 }),
            column({ width: fill, height: hug, gap: 16 }, [
              tx("AI Destekli Dikkat Takip", {
                style: {
                  fontSize: 56,
                  color: "#FFFFFF",
                  bold: true,
                  fontFace: "Aptos Display",
                },
                width: fill,
              }),
              tx("ve Analiz Sistemi", {
                style: {
                  fontSize: 56,
                  color: "#FFFFFF",
                  bold: true,
                  fontFace: "Aptos Display",
                },
                width: fill,
              }),
            ]),
            tx(
              "Webcam görüntüsünden göz, kafa pozu ve yorgunluk sinyalleriyle gerçek zamanlı dikkat skoru üretimi.",
              { style: style(27, "#C7D2FE"), width: wrap(900) },
            ),
            row({ width: fill, height: hug, gap: 14 }, [
              chip("OpenCV", C.blue),
              chip("MediaPipe", C.teal),
              chip("Python", C.green),
            ]),
          ]),
          layers({ width: fill, height: fill }, [
            shape({ width: fill, height: fill, fill: "#111C2F" }),
            column(
              {
                width: fill,
                height: fill,
                padding: 56,
                justify: "center",
                gap: 34,
              },
              [
                tx("Canlı analiz hattı", {
                  style: style(31, "#E0F2FE", true),
                }),
                column({ width: fill, height: hug, gap: 22 }, [
                  row({ width: fill, height: hug, gap: 18, align: "center" }, [
                    tx("01", { style: style(40, C.cyan, true), width: fixed(70) }),
                    tx("Kamera görüntüsü", { style: style(28, "#E0F2FE", true), width: fill }),
                  ]),
                  row({ width: fill, height: hug, gap: 18, align: "center" }, [
                    tx("02", { style: style(40, C.cyan, true), width: fixed(70) }),
                    tx("Face Mesh analizi", { style: style(28, "#E0F2FE", true), width: fill }),
                  ]),
                  row({ width: fill, height: hug, gap: 18, align: "center" }, [
                    tx("03", { style: style(40, C.cyan, true), width: fixed(70) }),
                    tx("Dikkat skoru", { style: style(28, "#E0F2FE", true), width: fill }),
                  ]),
                ]),
                tx(
                  "Gözler 5 saniyeden fazla kapalı kalırsa alarm; oturum sonunda CSV ve grafik çıktısı.",
                  { style: style(24, "#B6C7E6"), width: wrap(650) },
                ),
              ],
            ),
          ]),
        ],
      ),
    ]),
  );
}

{
  const s = slideBase();
  compose(
    s,
    column({ width: fill, height: fill, padding: { x: 88, y: 66 }, gap: 44 }, [
      titleStack(
        "Projenin amacı",
        "Kullanıcının dikkat durumunu görüntü işleme ve yüz landmark analiziyle canlı takip etmek.",
      ),
      grid({ width: fill, height: fill, columns: [fr(1), fr(1)], columnGap: 60 }, [
        column({ width: fill, height: hug, gap: 26 }, [
          bulletLine(
            "Anlık takip",
            "Kamera görüntüsü kare kare analiz edilir ve dikkat skoru gerçek zamanlı güncellenir.",
            C.blue,
          ),
          bulletLine(
            "Davranış analizi",
            "Göz açıklığı, göz kapalı kalma süresi, kafa yönü ve yüz algılama birlikte değerlendirilir.",
            C.teal,
          ),
          bulletLine(
            "Sonradan inceleme",
            "Oturum verileri CSV dosyasına kaydedilir ve dikkat grafiği üretilir.",
            C.green,
          ),
        ]),
        layers({ width: fill, height: fill }, [
          shape({ width: fill, height: fill, fill: "#EAF2FF" }),
          column({ width: fill, height: fill, padding: 44, justify: "center", gap: 20 }, [
            tx("Attention Score", { style: style(34, C.blue, true), width: hug }),
            tx("0 - 100", {
              style: {
                fontSize: 96,
                color: C.ink,
                bold: true,
                fontFace: "Aptos Display",
              },
              width: hug,
            }),
            tx("Yüz var + gözler açık olduğunda yükselir; göz kapanması ve yüz kaybında düşer.", {
              style: style(25, C.muted),
              width: wrap(630),
            }),
          ]),
        ]),
      ]),
      footer(2),
    ]),
  );
}

{
  const s = slideBase();
  const tech = [
    ["Python", "Ana uygulama dili"],
    ["OpenCV", "Kamera ve görüntü işleme"],
    ["MediaPipe", "Face Mesh landmark çıkarımı"],
    ["NumPy", "Matematiksel hesaplamalar"],
    ["Pandas", "CSV veri kaydı"],
    ["Matplotlib", "Oturum grafikleri"],
  ];
  compose(
    s,
    column({ width: fill, height: fill, padding: { x: 88, y: 66 }, gap: 42 }, [
      titleStack("Kullanılan teknolojiler", "Her kütüphane sistemin belirli bir katmanını taşır.", C.teal),
      grid(
        {
          width: fill,
          height: fill,
          columns: [fr(1), fr(1), fr(1)],
          rows: [fr(1), fr(1)],
          columnGap: 26,
          rowGap: 26,
        },
        tech.map(([a, b], i) =>
          panel(
            {
              width: fill,
              height: fill,
              padding: 28,
              fill: i % 2 ? "#FFFFFF" : "#ECFDF5",
            },
            column({ width: fill, height: fill, gap: 10, justify: "center" }, [
              tx(a, { style: style(36, i % 2 ? C.ink : C.teal, true) }),
              tx(b, { style: style(23, C.muted) }),
            ]),
          ),
        ),
      ),
      footer(3),
    ]),
  );
}

{
  const s = slideBase();
  const steps = [
    ["Kamera", "OpenCV kare alır"],
    ["Face Mesh", "Yüz landmark çıkarır"],
    ["Göz analizi", "EAR ve kapanma süresi"],
    ["Kafa pozu", "Yaw / pitch / roll"],
    ["Skor", "0-100 dikkat puanı"],
    ["Çıktı", "CSV + grafik"],
  ];
  compose(
    s,
    column({ width: fill, height: fill, padding: { x: 88, y: 66 }, gap: 42 }, [
      titleStack("Sistem mimarisi", "Kamera akışından oturum raporuna kadar uçtan uca analiz hattı.", C.blue),
      grid(
        {
          width: fill,
          height: fill,
          columns: [fr(1), fr(1), fr(1)],
          rows: [fr(1), fr(1)],
          columnGap: 28,
          rowGap: 26,
        },
        steps.map(([a, b], i) =>
          panel(
            { fill: "#FFFFFF", padding: 28 },
            row({ width: fill, height: fill, gap: 22, align: "center" }, [
              shape({ width: fixed(72), height: fixed(72), fill: [C.blue, C.teal, C.green, C.amber, C.red, C.ink][i] }),
              column({ width: fill, height: hug, gap: 8 }, [
                tx(a, { style: style(28, C.ink, true), width: fill }),
                tx(b, { style: style(21, C.muted), width: fill }),
              ]),
            ]),
          ),
        ),
      ),
      tx("Bu yapı modülerdir: kamera, göz takibi, kafa pozu, skor ve kayıt ayrı dosyalarda tutulur.", {
        style: style(27, C.muted),
        width: wrap(1360),
      }),
      footer(4),
    ]),
  );
}

{
  const s = slideBase();
  compose(
    s,
    grid({ width: fill, height: fill, columns: [fr(0.95), fr(1.05)], padding: { x: 88, y: 66 }, columnGap: 70 }, [
      column({ width: fill, height: fill, gap: 36, justify: "center" }, [
        titleStack("Face Mesh modülü", "MediaPipe yüzdeki landmark noktalarını çıkarır.", C.teal),
        bulletLine(
          "468 noktalı yüz haritası",
          "Temel Face Mesh modeli yüzün göz, burun, ağız ve çene bölgelerini sayısal noktalara dönüştürür.",
          C.teal,
        ),
        bulletLine(
          "Projede kullanılan noktalar",
          "Göz analizi için 33, 160, 158, 133, 153, 144 ve sağ göz karşılıkları kullanılır.",
          C.blue,
        ),
      ]),
      layers({ width: fill, height: fill }, [
        shape({ width: fill, height: fill, fill: "#E7F8F5" }),
        grid(
          {
            width: fill,
            height: fill,
            columns: [fr(1), fr(1), fr(1)],
            rows: [fr(1), fr(1), fr(1)],
            padding: 70,
            columnGap: 24,
            rowGap: 24,
          },
          Array.from({ length: 9 }).map((_, i) =>
            panel(
              {
                fill: i === 4 ? C.teal : "#FFFFFF",
                padding: 16,
              },
              tx(i === 4 ? "Yüz landmark ağı" : `Nokta ${i + 1}`, {
                style: style(i === 4 ? 28 : 20, i === 4 ? "#FFFFFF" : C.muted, i === 4),
                width: fill,
              }),
            ),
          ),
        ),
      ]),
    ]),
  );
}

{
  const s = slideBase();
  compose(
    s,
    column({ width: fill, height: fill, padding: { x: 88, y: 66 }, gap: 42 }, [
      titleStack("Göz ve yorgunluk analizi", "EAR, kapalı kalma süresi ve PERCLOS birlikte kullanılır.", C.green),
      grid({ width: fill, height: fill, columns: [fr(1), fr(1), fr(1)], columnGap: 32 }, [
        panel({ fill: "#FFFFFF", padding: 34 }, column({ width: fill, height: fill, gap: 18, justify: "center" }, [
          tx("EAR", { style: style(48, C.green, true) }),
          tx("Göz açıklık oranı. Dikey/yatay mesafe oranı düşerse göz kapalı kabul edilir.", { style: style(24, C.muted), width: wrap(470) }),
        ])),
        panel({ fill: "#FFF7ED", padding: 34 }, column({ width: fill, height: fill, gap: 18, justify: "center" }, [
          tx("5 saniye", { style: style(48, C.amber, true) }),
          tx("Gözler kesintisiz 5 saniye kapalı kalırsa kritik yorgunluk ve beep alarmı oluşur.", { style: style(24, C.muted), width: wrap(470) }),
        ])),
        panel({ fill: "#EFF6FF", padding: 34 }, column({ width: fill, height: fill, gap: 18, justify: "center" }, [
          tx("PERCLOS", { style: style(48, C.blue, true) }),
          tx("Son 60 saniyede gözlerin kapalı kalma oranı. Yüksek oran uyuklama eğilimini gösterir.", { style: style(24, C.muted), width: wrap(470) }),
        ])),
      ]),
      footer(6),
    ]),
  );
}

{
  const s = slideBase();
  compose(
    s,
    grid({ width: fill, height: fill, columns: [fr(1), fr(1)], padding: { x: 88, y: 66 }, columnGap: 70 }, [
      column({ width: fill, height: fill, gap: 34, justify: "center" }, [
        titleStack("Head Pose Estimation", "Burun, çene, göz ve ağız noktalarından kafa yönü tahmin edilir.", C.amber),
        bulletLine("Yaw", "Sağa veya sola bakma hareketi.", C.amber),
        bulletLine("Pitch", "Yukarı veya aşağı bakma hareketi.", C.blue),
        bulletLine("Roll", "Başın yana eğilme açısı.", C.teal),
      ]),
      column({ width: fill, height: fill, gap: 28, justify: "center" }, [
        row({ width: fill, height: hug, gap: 22, align: "center" }, [
          sectionNumber("←", "sol", C.amber),
          sectionNumber("↑", "yukarı", C.blue),
          sectionNumber("→", "sağ", C.amber),
        ]),
        row({ width: fill, height: hug, gap: 22, align: "center" }, [
          sectionNumber("↧", "aşağı", C.red),
          sectionNumber("✓", "odak", C.green),
        ]),
        tx("Kafa pozu tek başına cezalandırılmaz; gözler açık ve yüz algılanıyorsa skor toparlanır.", {
          style: style(26, C.muted),
          width: wrap(760),
        }),
      ]),
    ]),
  );
}

{
  const s = slideBase();
  compose(
    s,
    column({ width: fill, height: fill, padding: { x: 88, y: 66 }, gap: 36 }, [
      titleStack("Attention Score algoritması", "Skor 0 ile 100 arasında dinamik olarak güncellenir.", C.blue),
      chart({
        name: "score-chart",
        chartType: "line",
        width: fill,
        height: fixed(430),
        config: {
          title: "Örnek oturum dikkat skoru",
          categories: ["0s", "10s", "20s", "30s", "40s", "50s", "60s"],
          series: [{ name: "Attention Score", values: [75, 82, 89, 78, 64, 72, 91] }],
        },
      }),
      row({ width: fill, height: hug, gap: 36 }, [
        bulletLine("Artar", "Yüz algılanıyor ve gözler açıksa skor yükselir.", C.green),
        bulletLine("Azalır", "Yüz kaybolursa, gözler kapanırsa veya yorgunluk kritikleşirse düşer.", C.red),
      ]),
      footer(8),
    ]),
  );
}

{
  const s = slideBase();
  compose(
    s,
    column({ width: fill, height: fill, padding: { x: 88, y: 66 }, gap: 42 }, [
      titleStack("Veri kaydı ve grafikler", "Sistem anlık analizi oturum sonunda incelenebilir çıktıya dönüştürür.", C.green),
      grid({ width: fill, height: fill, columns: [fr(1), fr(1)], columnGap: 42 }, [
        column({ width: fill, height: fill, gap: 20, justify: "center" }, [
          tx("CSV kayıt alanları", { style: style(36, C.ink, true) }),
          tx("elapsed_seconds\nattention_score\nfatigue_level\nperclos\nhead_direction\nblink_count", {
            style: { fontSize: 30, color: C.teal, fontFace: "Consolas" },
            width: wrap(650),
          }),
        ]),
        column({ width: fill, height: fill, gap: 20, justify: "center" }, [
          tx("Grafik çıktısı", { style: style(36, C.ink, true) }),
          tx("Oturum boyunca dikkat skorunun zamana göre değişimi Matplotlib ile PNG olarak üretilir.", {
            style: style(27, C.muted),
            width: wrap(700),
          }),
          row({ width: fill, height: hug, gap: 14 }, [
            chip("data/*.csv", C.teal),
            chip("graphs/*.png", C.green),
          ]),
        ]),
      ]),
      footer(9),
    ]),
  );
}

{
  const s = slideBase();
  compose(
    s,
    grid({ width: fill, height: fill, columns: [fr(0.9), fr(1.1)], padding: { x: 88, y: 66 }, columnGap: 64 }, [
      column({ width: fill, height: fill, gap: 34, justify: "center" }, [
        column({ width: fill, height: hug, gap: 18 }, [
          rule({ width: fixed(160), stroke: C.blue, weight: 6 }),
          tx("Uygulamanın hedefi", { style: style(46, C.ink, true), width: fill }),
          tx("Davranışı anlamlandıran ve oturum sonunda analiz edilebilen bir takip sistemi kurmak.", {
            style: style(24, C.muted),
            width: wrap(700),
          }),
        ]),
        tx("Proje, dikkat durumunu sadece gözlemlemek yerine sayısal ve kaydedilebilir bir veriye dönüştürür.", {
          style: style(30, C.muted),
          width: wrap(780),
        }),
      ]),
      column({ width: fill, height: fill, gap: 54, justify: "center" }, [
        bulletLine("Anlık farkındalık", "Kullanıcı dikkatinin düştüğünü oturum sırasında görebilir.", C.green),
        bulletLine("Ölçülebilir öğrenme", "Skor, yorgunluk ve kafa yönü zaman çizelgesine kaydedilir.", C.teal),
        bulletLine("Geliştirilebilir altyapı", "Toplanan veriler ileride AI modeli için temel oluşturabilir.", C.amber),
      ]),
    ]),
  );
}

{
  const s = slideBase();
  const areas = [
    ["Eğitim", "Ders sırasında öğrencinin odak durumunu takip etmek."],
    ["Online eğitim", "Uzaktan derslerde ekran başı dikkat değişimini izlemek."],
    ["Bireysel çalışma", "Kullanıcının kendi çalışma verimini analiz etmesi."],
    ["Araştırma", "Dikkat, yorgunluk ve davranış verileriyle deneysel çalışma yapmak."],
  ];
  compose(
    s,
    column({ width: fill, height: fill, padding: { x: 88, y: 66 }, gap: 42 }, [
      titleStack("Kullanım alanları", "Sistem farklı öğrenme ve odaklanma senaryolarına uyarlanabilir.", C.teal),
      grid(
        { width: fill, height: fill, columns: [fr(1), fr(1)], rows: [fr(1), fr(1)], columnGap: 30, rowGap: 28 },
        areas.map(([name, desc], i) =>
          panel(
            { fill: i % 2 ? "#FFFFFF" : "#ECFDF5", padding: 34 },
            column({ width: fill, height: fill, gap: 14, justify: "center" }, [
              tx(name, { style: style(38, i % 2 ? C.ink : C.teal, true), width: fill }),
              tx(desc, { style: style(25, C.muted), width: wrap(720) }),
            ]),
          ),
        ),
      ),
      footer(11),
    ]),
  );
}

{
  const s = slideBase();
  const roadmap = [
    ["1", "Kalibrasyon", "Kişiye özel göz açıklığı ve kafa yönü eşikleri."],
    ["2", "PDF rapor", "Oturum sonunda grafik, özet ve yorum içeren rapor."],
    ["3", "Web dashboard", "Canlı skorları tarayıcıda modern panelle izleme."],
    ["4", "AI modeli", "Toplanan verilerle dikkat tahmini yapan model."],
    ["5", "Çoklu kullanıcı", "Sınıf veya laboratuvar ortamında birden fazla kullanıcı."],
  ];
  compose(
    s,
    column({ width: fill, height: fill, padding: { x: 88, y: 66 }, gap: 38 }, [
      column({ width: fill, height: hug, gap: 18 }, [
        rule({ width: fixed(160), stroke: C.green, weight: 6 }),
        tx("Gelecek planı", { style: style(50, C.ink, true), width: fill }),
        tx("Proje modüler olduğu için daha profesyonel bir ürüne genişletilebilir.", {
          style: style(25, C.muted),
          width: wrap(1180),
        }),
      ]),
      column(
        { width: fill, height: fill, gap: 18 },
        roadmap.map(([num, name, desc], i) =>
          row({ width: fill, height: grow(1), gap: 24, align: "center" }, [
            tx(num, { style: style(42, [C.blue, C.teal, C.green, C.amber, C.red][i], true), width: fixed(62) }),
            column({ width: fill, height: hug, gap: 5 }, [
              tx(name, { style: style(30, C.ink, true), width: fill }),
              tx(desc, { style: style(23, C.muted), width: fill }),
            ]),
          ]),
        ),
      ),
      footer(12),
    ]),
  );
}

{
  const s = slideBase();
  compose(
    s,
    grid({ width: fill, height: fill, columns: [fr(1), fr(1)], padding: { x: 88, y: 66 }, columnGap: 58 }, [
      column({ width: fill, height: fill, gap: 34, justify: "center" }, [
        column({ width: fill, height: hug, gap: 18 }, [
          rule({ width: fixed(160), stroke: C.red, weight: 6 }),
          tx("Sınırlılıklar ve etik", { style: style(46, C.ink, true), width: fill }),
          tx("Dikkat takibi teknik olduğu kadar sorumlu kullanım gerektirir.", {
            style: style(24, C.muted),
            width: wrap(740),
          }),
        ]),
        tx("Sistem karar verici bir yargı mekanizması değil, destekleyici analiz aracıdır.", {
          style: style(30, C.muted),
          width: wrap(780),
        }),
      ]),
      column({ width: fill, height: fill, gap: 24, justify: "center" }, [
        bulletLine("Ortam etkisi", "Işık, kamera açısı ve gözlük gibi durumlar ölçümü etkileyebilir.", C.amber),
        bulletLine("Kişisel farklar", "Her kullanıcının göz yapısı ve oturma pozisyonu farklıdır; kalibrasyon önemlidir.", C.blue),
        bulletLine("Gizlilik", "Kamera verisi dikkatli kullanılmalı, kullanıcı izni ve veri güvenliği sağlanmalıdır.", C.red),
        bulletLine("Yorumlama", "Düşük skor tek başına başarısızlık değil; yorgunluk veya ortam koşulu da olabilir.", C.teal),
      ]),
    ]),
  );
}

{
  const s = slideBase();
  const people = [
    ["Bedirhan", "Kamera, OpenCV, Face Mesh, göz landmark noktaları", C.blue],
    ["Oğuz", "Kafa pozu, dikkat skoru, PERCLOS, yorgunluk ve alarm", C.amber],
    ["Bahadır", "Veri kaydı, grafikler, sunum akışı ve canlı demo", C.green],
  ];
  compose(
    s,
    column({ width: fill, height: fill, padding: { x: 88, y: 66 }, gap: 44 }, [
      titleStack("Ekip görev dağılımı", "Her kişi sistemin ayrı bir katmanını anlatır ve demoda gösterir.", C.teal),
      grid(
        { width: fill, height: fill, columns: [fr(1), fr(1), fr(1)], columnGap: 32 },
        people.map(([name, desc, color]) =>
          panel({ fill: "#FFFFFF", padding: 34 }, column({ width: fill, height: fill, gap: 22, justify: "center" }, [
            tx(name, { style: style(46, color, true) }),
            tx(desc, { style: style(25, C.muted), width: wrap(470) }),
          ])),
        ),
      ),
      footer(14),
    ]),
  );
}

{
  const s = slideBase();
  compose(
    s,
    grid({ width: fill, height: fill, columns: [fr(1), fr(1)], padding: { x: 88, y: 66 }, columnGap: 62 }, [
      column({ width: fill, height: fill, gap: 34, justify: "center" }, [
        titleStack("Canlı demo akışı", "Sunumun sonunda sistemin çalışan hali gösterilir.", C.red),
        bulletLine("1. Programı başlat", "python main.py komutu ile kamera penceresi açılır.", C.blue),
        bulletLine("2. Davranışları göster", "Ekrana bakma, baş çevirme, göz kapatma ve yorgunluk satırları izlenir.", C.teal),
        bulletLine("3. Oturumu bitir", "q ile kapanır; CSV ve grafik dosyaları gösterilir.", C.green),
      ]),
      layers({ width: fill, height: fill }, [
        shape({ width: fill, height: fill, fill: "#111827" }),
        column({ width: fill, height: fill, padding: 50, gap: 24, justify: "center" }, [
          tx("Beklenen sonuç", { style: style(34, "#E5E7EB", true) }),
          tx(
            "Kullanıcı davranışlarını yorumlayan, anlık skor üreten, alarm veren ve oturum çıktısı oluşturan yapay zeka destekli dikkat takip sistemi.",
            { style: style(34, "#FFFFFF", true), width: wrap(700) },
          ),
          tx("Geliştirme fikirleri: PDF rapor, web dashboard, kullanıcı geçmişi, makine öğrenmesi modeli.", {
            style: style(24, "#CBD5E1"),
            width: wrap(680),
          }),
        ]),
      ]),
    ]),
  );
}

const pptxBlob = await PresentationFile.exportPptx(pres);
await pptxBlob.save(pptxPath);

const previewPaths = [];
for (let i = 0; i < pres.slides.count; i += 1) {
  const slide = pres.slides.getItem(i);
  const png = await slide.export({ format: "png" });
  const previewPath = path.join(previewDir, `slide_${String(i + 1).padStart(2, "0")}.png`);
  await fs.writeFile(previewPath, Buffer.from(await png.arrayBuffer()));
  previewPaths.push(previewPath);
}

nodeRepl.write(JSON.stringify({ pptxPath, previewDir, slides: pres.slides.count, previewPaths }, null, 2));
