Nasıl Çalıştırılır 


Örnek:
python3 plotting_script_new.py -a HZZ -r HZZ -H hZ2mass -m 100
Log-Y isteyen bir örnek:
python3 plotting_script_new.py -a ttbar -r TTbar -H hist_leadjet_pt -m 1e8 -l
Yeni bir analiz adı (ilk çalıştırmada dosyaları sorar):
python3 plotting_script_new.py -a MyNew -r SR1 -H hMt2 -m 200



Parametreler: 
-a, --analysis : Analiz adı (ör. HZZ, Zboson, ttbar veya yeni bir isim)
-r, --region : ROOT içindeki klasör adı (ör. HZZ, Zll, TTbar)
-H, --histogram : Histogram adı (ör. hZ2mass)
-m, --max : Üst pad Y ekseni maksimumu (ör. 100, 1e6)
-l, --log : Üst pad’de log-Y açar (opsiyonel)


JSON nedir, burada ne işe yarar?
• “analysis_config.json” scriptin yanında durur. Script açılırken bu dosyayı okur ve kendi dahili ayarlarıyla birleştirir.
• Eğer -a ile verdiğiniz analiz adı tanımsızsa, script sizden DATA dosyasını, MC dosyalarını ve isterseniz stack sırasını ister; sonra bunları analysis_config.json’a kaydeder.
• Bir dahaki çalıştırmada otomatik kullanılır; tekrar sormaz.


JSON’u sıfırlamak istersen:
rm analysis_config.json
(sonraki çalıştırmada interaktif kurulum yeniden sorulur)


İlk kez yeni analiz eklerken terminalde ne göreceğim?
• Script şu sırayla sorar:
DATA ROOT dosyası (ör: /path/data.root veya data.root)
MC ROOT dosyaları (virgülle ayırın, ör: zjets.root, ttbar.root)
(Opsiyonel) Stack sırası (virgülle), boş bırakırsanız dosya sırası kullanılır.
• Renkleri ve etiketleri otomatik atar, analysis_config.json’a kaydeder ve plotu üretir.



