# Bölüm 11 kontrol kaydı

Modelica 3.6 resmî dil belirtimi ve OpenModelica 1.26 Scripting API incelendi. Bağımsız JavaScript RK4 sonuçları:
[
  {
    "h": 0.002,
    "alpha": 0.0039,
    "i": 1.8095013830963396,
    "w": 3.6208104297276305,
    "theta": 71.47260236851464,
    "T": 304.6235404811568,
    "R": 2.050493615753023,
    "Ein": 146.5660151667574,
    "Eout": 16.93136143275544,
    "maxResidual": 0.0000015234046282230906
  },
  {
    "h": 0.001,
    "alpha": 0.0039,
    "i": 1.8095013834435594,
    "w": 3.6208104304276145,
    "theta": 71.47260238458112,
    "T": 304.62354042675196,
    "R": 2.0504936153286653,
    "Ein": 146.5660151995896,
    "Eout": 16.931361119425294,
    "maxResidual": 8.919958061071043e-8
  },
  {
    "h": 0.002,
    "alpha": 0,
    "i": 1.8518518518518543,
    "w": 3.7037037037036526,
    "theta": 72.32510288066305,
    "T": 304.70540442776934,
    "R": 2,
    "Ein": 148.3539094650302,
    "Eout": 17.074354668873852,
    "maxResidual": 0.0000015233457334451472
  },
  {
    "h": 0.001,
    "alpha": 0,
    "i": 1.851851851851857,
    "w": 3.703703703703603,
    "theta": 72.32510288067549,
    "T": 304.70540437192847,
    "R": 2,
    "Ein": 148.35390946506598,
    "Eout": 17.074354351589722,
    "maxResidual": 8.920979777116145e-8
  }
]

Python referans betiğinin yerel kopyası Python 3 ile çalıştırıldı; tüm assert kontrolleri geçti ve her senaryo için 2001 veri satırlı CSV oluşturuldu. Yerel kopya SHA-256: 4d1164cf710103f374510627c786901200fafdca2aa6d227ce302e2dcb2f0dfb. Çıktılar yukarıdaki JavaScript hesabıyla örtüştü. OpenModelica bu ortamda kurulu olmadığından Modelica derlemesi ve yürütmesi yapılmadı; LaTeX derlenmedi. Fiziksel ölçüm yok. Araçlar arası kabul ölçütleri öneri, sonuç değil. Bölüm taslak.


## 120 saniyelik genişletme
Bağımsız JavaScript RK4 hesabı 1 ms ve 2 ms adımlarıyla tamamlandı; sonuçlar chapter-11-long-run.json dosyasında. Yeni Python genişletme betiği bu turda doğrudan yürütülmedi; Modelica ve LaTeX derlemesi açık. Temel deney korunmuştur.
