# UYM-009 — Endüstriyel Haberleşme ve Dağıtık Kontrol Sistemleri

**Durum:** Geliştirme baskısı 0.17.0; 17/41 bölüm ilk taslak. Yayın kabulü henüz yok.

- [Akademik kapsam](book-plan.md)
- [Bölüm 1 — Ağlı kontrol problemini kurmak](chapters/01-agli-kontrol-problemi.tex)
- [Sayısal laboratuvar](simulations/python/ch01-networked-control.py)
- [Doğrulama kaydı](validation/ch01.md)

Depo kökünden: `make build BOOK=UYM-009`.
Sayısal laboratuvar: `python3 books/UYM-009/simulations/python/ch01-networked-control.py`.

- [Bölüm 2 — Bilgi, sinyal, kodlama ve kanal kapasitesi](chapters/02-bilgi-sinyal-kodlama.tex)
- [Bölüm 2 laboratuvarı](simulations/python/ch02-information.py): `python3 books/UYM-009/simulations/python/ch02-information.py`
- [Bölüm 2 doğrulama kaydı](validation/ch02.md)

- [Bölüm 3 — İletim hatları, empedans ve yansımalar](chapters/03-iletim-hatlari.tex)
- [Bölüm 3 laboratuvarı](simulations/python/ch03-transmission-lines.py): `python3 books/UYM-009/simulations/python/ch03-transmission-lines.py`
- [Bölüm 3 doğrulama kaydı](validation/ch03.md)

- [Bölüm 4 — Diferansiyel sinyaller, EMC ve topraklama](chapters/04-diferansiyel-emc-topraklama.tex)
- [Bölüm 4 laboratuvarı](simulations/python/ch04-emc.py): `python3 books/UYM-009/simulations/python/ch04-emc.py`
- [Bölüm 4 doğrulama kaydı](validation/ch04.md)

- [Bölüm 5 — Çerçeveleme, hata tespiti ve CRC](chapters/05-cerceveleme-crc.tex)
- [Bölüm 5 Python laboratuvarı](simulations/python/ch05-framing.py): `python3 books/UYM-009/simulations/python/ch05-framing.py`
- [Rust CRC/gövde örneği](code/rust/ch05_crc.rs)
- [C# CRC/gövde örneği](code/csharp/Ch05Crc.cs)
- [Bölüm 5 doğrulama kaydı](validation/ch05.md)

- [Bölüm 6 — Gecikme, jitter, kayıp ve veri tazeliği](chapters/06-gecikme-jitter-kayip.tex)
- [Bölüm 6 laboratuvarı](simulations/python/ch06-timing.py): `python3 books/UYM-009/simulations/python/ch06-timing.py`
- [Bölüm 6 doğrulama kaydı](validation/ch06.md)
- [Kısım I bütünleştirme kontrolü](validation/part-01.md)

- [Bölüm 7 — UART, RS-232, RS-422 ve RS-485](chapters/07-uart-rs232-rs422-rs485.tex)
- [Bölüm 7 Python laboratuvarı](simulations/python/ch07-serial.py): `python3 books/UYM-009/simulations/python/ch07-serial.py`
- [Rust BRG örneği](code/rust/ch07_brg.rs)
- [C# parçalı akış okuma örneği](code/csharp/Ch07SerialChunks.cs)
- [Bölüm 7 doğrulama kaydı](validation/ch07.md)

- [Bölüm 8 — SPI ve I2C](chapters/08-spi-i2c.tex)
- [Bölüm 8 Python laboratuvarı](simulations/python/ch08-spi-i2c.py): `python3 books/UYM-009/simulations/python/ch08-spi-i2c.py`
- [Rust SPI zamanlama örneği](code/rust/ch08_spi_timing.rs)
- [C# I2C birleşik işlem örneği](code/csharp/Ch08I2cCombined.cs)
- [Bölüm 8 doğrulama kaydı](validation/ch08.md)

- [Bölüm 9 — CAN fiziksel katmanı ve arbitraj](chapters/09-can-fiziksel-arbitraj.tex)
- [Bölüm 9 Python laboratuvarı](simulations/python/ch09-can.py): `python3 books/UYM-009/simulations/python/ch09-can.py`
- [Bölüm 9 doğrulama kaydı](validation/ch09.md)

- [Bölüm 10 — CAN FD, CANopen ve J1939](chapters/10-canfd-canopen-j1939.tex)
- [Bölüm 10 Python laboratuvarı](simulations/python/ch10-can-profiles.py): `python3 books/UYM-009/simulations/python/ch10-can-profiles.py`
- [Bölüm 10 doğrulama kaydı](validation/ch10.md)

- [Bölüm 11 — Modbus RTU ve Modbus TCP](chapters/11-modbus-rtu-tcp.tex)
- [Bölüm 11 Python laboratuvarı](simulations/python/ch11-modbus.py): `python3 books/UYM-009/simulations/python/ch11-modbus.py`
- [Rust CRC ve FC03 örneği](code/rust/ch11_modbus.rs)
- [C# MBAP örneği](code/csharp/Ch11Mbap.cs)
- [Bölüm 11 doğrulama kaydı](validation/ch11.md)

- [Bölüm 12 — PROFIBUS ve AS-Interface](chapters/12-profibus-asi.tex)
- [Bölüm 12 Python laboratuvarı](simulations/python/ch12-fieldbus.py): `python3 books/UYM-009/simulations/python/ch12-fieldbus.py`
- [Bölüm 12 doğrulama kaydı](validation/ch12.md)
- [Kısım II bütünleştirme kontrolü](validation/part-02.md)

- [Bölüm 13 — Ethernet fiziksel katmanı, MAC ve anahtarlama](chapters/13-ethernet-mac-anahtarlama.tex)
- [Bölüm 13 Python laboratuvarı](simulations/python/ch13-ethernet.py): `python3 books/UYM-009/simulations/python/ch13-ethernet.py`
- [Bölüm 13 doğrulama kaydı](validation/ch13.md)

- [Bölüm 14 — IP, adresleme, UDP ve TCP](chapters/14-ip-adresleme-udp-tcp.tex)
- [Bölüm 14 Python laboratuvarı](simulations/python/ch14-ip-transport.py): `python3 books/UYM-009/simulations/python/ch14-ip-transport.py`
- [Bölüm 14 doğrulama kaydı](validation/ch14.md)

- [Bölüm 15 — VLAN, QoS, multicast ve ağ topolojileri](chapters/15-vlan-qos-multicast.tex)
- [Bölüm 15 Python laboratuvarı](simulations/python/ch15-qos.py): `python3 books/UYM-009/simulations/python/ch15-qos.py`
- [Bölüm 15 doğrulama kaydı](validation/ch15.md)

- [Bölüm 16 — EtherCAT ve çevrimsel süreç verisi](chapters/16-ethercat-surec-verisi.tex)
- [Bölüm 16 Python laboratuvarı](simulations/python/ch16-ethercat.py): `python3 books/UYM-009/simulations/python/ch16-ethercat.py`
- [Bölüm 16 doğrulama kaydı](validation/ch16.md)

- [Bölüm 17 — PROFINET RT ve IRT](chapters/17-profinet-rt-irt.tex)
- [Bölüm 17 Python laboratuvarı](simulations/python/ch17-profinet.py): `python3 books/UYM-009/simulations/python/ch17-profinet.py`
- [Bölüm 17 doğrulama kaydı](validation/ch17.md)
