import psycopg2 as pg
from tabulate import tabulate
from datetime import datetime

# Koneksi Database
conn = pg.connect(
    host="localhost",
    database="terakhir",
    user="postgres",
    password="Yogan1416",
    port="5432"
)
mycursor = conn.cursor()

# Variabel Global
pk_user_recent = None
user_recent = ''
nama_user = ''
role_user = ''

def kekosongan(prompt):
    """Meminta input yang tidak boleh kosong"""
    while True:
        value = input(f'{prompt}: ').strip()
        if value:
            return value
        print(f"{prompt} tidak boleh kosong!")

# ==================== FUNGSI OBAT & BARANG ====================
def lihat_stok_obat():
    print("\n=== LIHAT STOK OBAT ===")
    try:
        mycursor.execute("""
            SELECT p.id_produk, p.nama_produk, p.harga, p.stok,
                   d.tanggal_kadaluarsa
            FROM produk p
            LEFT JOIN detail_obat d ON p.id_produk = d.produk_id
            WHERE p.jenis_produk = 'Obat' AND p.stok > 0
            ORDER BY p.nama_produk
        """)
        obat = mycursor.fetchall()
        
        if obat:
            headers = ["ID", "Nama Obat", "Harga", "Stok", "Kadaluarsa"]
            print(tabulate(obat, headers=headers, tablefmt="fancy_grid"))
        else:
            print("Tidak ada obat dalam stok")
    except Exception as e:
        print(f"Error: {e}")
        conn.rollback()

def lihat_semua_obat():
    print("\n=== SEMUA DATA OBAT ===")
    try:
        mycursor.execute("""
            SELECT p.id_produk, p.nama_produk, p.harga, p.stok,
                   k.jenis_obat, d.tanggal_kadaluarsa
            FROM produk p
            LEFT JOIN kategori k ON p.kategori_id = k.id_kategori
            LEFT JOIN detail_obat d ON p.id_produk = d.produk_id
            WHERE p.jenis_produk = 'Obat'
            ORDER BY p.nama_produk
        """)
        obat = mycursor.fetchall()
        
        if obat:
            headers = ["ID", "Nama Obat", "Harga", "Stok", "Kategori", "Kadaluarsa"]
            print(tabulate(obat, headers=headers, tablefmt="fancy_grid"))
        else:
            print("Tidak ada data obat")
    except Exception as e:
        print(f"Error: {e}")
        conn.rollback()

def cari_obat():
    print("\n=== CARI OBAT ===")
    keyword = input("Masukkan nama obat atau kategori: ")
    
    try:
        mycursor.execute("""
            SELECT p.id_produk, p.nama_produk, p.harga, p.stok,
                   k.jenis_obat, d.tanggal_kadaluarsa
            FROM produk p
            LEFT JOIN kategori k ON p.kategori_id = k.id_kategori
            LEFT JOIN detail_obat d ON p.id_produk = d.produk_id
            WHERE p.jenis_produk = 'Obat'
            AND (p.nama_produk ILIKE %s OR k.jenis_obat ILIKE %s)
            ORDER BY p.nama_produk
        """, (f'%{keyword}%', f'%{keyword}%'))
        obat = mycursor.fetchall()
        
        if obat:
            headers = ["ID", "Nama Obat", "Harga", "Stok", "Kategori", "Kadaluarsa"]
            print(tabulate(obat, headers=headers, tablefmt="fancy_grid"))
        else:
            print(f"Tidak ditemukan obat dengan kata kunci '{keyword}'")
    except Exception as e:
        print(f"Error: {e}")
        conn.rollback()

def lihat_detail_obat():
    print("\n=== LIHAT DETAIL OBAT ===")
    try:
        id_obat = int(input("Masukkan ID Obat: "))
        
        mycursor.execute("""
            SELECT p.nama_produk, p.harga, p.stok, k.jenis_obat,
                   d.komposisi, d.dosis, d.tanggal_kadaluarsa, 
                   d.aturan_pakai, d.efek_samping
            FROM produk p
            LEFT JOIN kategori k ON p.kategori_id = k.id_kategori
            LEFT JOIN detail_obat d ON p.id_produk = d.produk_id
            WHERE p.id_produk = %s AND p.jenis_produk = 'Obat'
        """, (id_obat,))
        detail = mycursor.fetchone()
        
        if detail:
            print(f"\n=== DETAIL LENGKAP OBAT ===")
            print(f"Nama: {detail[0]}")
            print(f"Harga: Rp{detail[1]:,.2f}")
            print(f"Stok: {detail[2]}")
            print(f"Kategori: {detail[3]}")
            print(f"Komposisi: {detail[4] or 'Tidak tercantum'}")
            print(f"Dosis: {detail[5] or 'Tidak tercantum'}")
            print(f"Tanggal Kadaluarsa: {detail[6] or 'Tidak tercantum'}")
            print(f"Aturan Pakai: {detail[7] or 'Tidak tercantum'}")
            print(f"Efek Samping: {detail[8] or 'Tidak tercantum'}")
        else:
            print("Obat tidak ditemukan!")
            
    except ValueError:
        print("ID harus berupa angka!")
    except Exception as e:
        print(f"Error: {e}")
        conn.rollback()

def lihat_semua_barang_non_obat():
    print("\n=== SEMUA DATA BARANG NON OBAT ===")
    try:
        mycursor.execute("""
            SELECT p.id_produk, p.nama_produk, p.harga, p.stok,
                   d.merk, d.jenis_barang
            FROM produk p
            LEFT JOIN detail_barang_non_obat d ON p.id_produk = d.produk_id
            WHERE p.jenis_produk = 'Barang Non-Obat'
            ORDER BY p.nama_produk
        """)
        barang = mycursor.fetchall()
        
        if barang:
            headers = ["ID", "Nama Barang", "Harga", "Stok", "Merk", "Jenis"]
            print(tabulate(barang, headers=headers, tablefmt="fancy_grid"))
        else:
            print("Tidak ada data barang non obat")
    except Exception as e:
        print(f"Error: {e}")
        conn.rollback()

def lihat_stok_barang_non_obat():
    print("\n=== LIHAT STOK BARANG NON OBAT ===")
    try:
        mycursor.execute("""
            SELECT p.id_produk, p.nama_produk, p.harga, p.stok,
                   d.merk, d.jenis_barang
            FROM produk p
            LEFT JOIN detail_barang_non_obat d ON p.id_produk = d.produk_id
            WHERE p.jenis_produk = 'Barang Non-Obat' AND p.stok > 0
            ORDER BY p.nama_produk
        """)
        barang = mycursor.fetchall()
        
        if barang:
            headers = ["ID", "Nama Barang", "Harga", "Stok", "Merk", "Jenis"]
            print(tabulate(barang, headers=headers, tablefmt="fancy_grid"))
        else:
            print("Tidak ada barang non obat dalam stok")
    except Exception as e:
        print(f"Error: {e}")
        conn.rollback()

def cari_barang_non_obat():
    print("\n=== CARI BARANG NON OBAT ===")
    keyword = input("Masukkan nama barang atau merk: ")
    
    try:
        mycursor.execute("""
            SELECT p.id_produk, p.nama_produk, p.harga, p.stok,
                   d.merk, d.jenis_barang
            FROM produk p
            LEFT JOIN detail_barang_non_obat d ON p.id_produk = d.produk_id
            WHERE p.jenis_produk = 'Barang Non-Obat'
            AND (p.nama_produk ILIKE %s OR d.merk ILIKE %s)
            ORDER BY p.nama_produk
        """, (f'%{keyword}%', f'%{keyword}%'))
        barang = mycursor.fetchall()
        
        if barang:
            headers = ["ID", "Nama Barang", "Harga", "Stok", "Merk", "Jenis"]
            print(tabulate(barang, headers=headers, tablefmt="fancy_grid"))
        else:
            print(f"Tidak ditemukan barang dengan kata kunci '{keyword}'")
    except Exception as e:
        print(f"Error: {e}")
        conn.rollback()

def tambah_barang_non_obat():
    print("\n=== TAMBAH BARANG NON OBAT BARU ===")
    
    try:
        nama_barang = kekosongan('Nama Barang')
        harga = float(kekosongan('Harga'))
        stok = int(kekosongan('Stok'))
        satuan = input("Satuan (kosongkan jika tidak ada): ")
        
        mycursor.execute("""
            INSERT INTO produk (nama_produk, jenis_produk, harga, stok, satuan)
            VALUES (%s, 'Barang Non-Obat', %s, %s, %s)
            RETURNING id_produk
        """, (nama_barang, harga, stok, satuan))
        id_produk_baru = mycursor.fetchone()[0]
        
        print("\n=== DATA DETAIL BARANG ===")
        merk = input("Merk (kosongkan jika tidak ada): ")
        jenis_barang = input("Jenis Barang (kosongkan jika tidak ada): ")
        bahan = input("Bahan (kosongkan jika tidak ada): ")
        warna = input("Warna (kosongkan jika tidak ada): ")
        ukuran = input("Ukuran (kosongkan jika tidak ada): ")
        
        if any([merk.strip(), jenis_barang.strip(), bahan.strip(), warna.strip(), ukuran.strip()]):
            mycursor.execute("""
                INSERT INTO detail_barang_non_obat (produk_id, merk, jenis_barang, bahan, warna, ukuran)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (id_produk_baru, merk or None, jenis_barang or None, bahan or None, warna or None, ukuran or None))
        
        conn.commit()
        print("Barang non obat berhasil ditambahkan!")
        
    except Exception as e:
        conn.rollback()
        print(f"Gagal menambah barang: {e}")

def edit_barang_non_obat():
    print("\n=== EDIT BARANG NON OBAT ===")
    lihat_semua_barang_non_obat()
    
    try:
        id_produk = int(input("\nMasukkan ID Barang yang akan diedit: "))
        
        mycursor.execute("SELECT EXISTS(SELECT 1 FROM produk WHERE id_produk = %s AND jenis_produk = 'Barang Non-Obat')", (id_produk,))
        if not mycursor.fetchone()[0]:
            print("Barang tidak ditemukan!")
            return
        
        print("\n=== EDIT DATA DASAR BARANG ===")
        print("Kosongkan field jika tidak ingin mengubah")
        nama_baru = input("Nama Barang Baru: ")
        harga_baru = input("Harga Baru: ")
        stok_baru = input("Stok Baru: ")
        satuan_baru = input("Satuan Baru: ")
        
        update_query = "UPDATE produk SET "
        updates = []
        params = []
        
        if nama_baru.strip():
            updates.append("nama_produk = %s")
            params.append(nama_baru)
        if harga_baru.strip():
            updates.append("harga = %s")
            params.append(float(harga_baru))
        if stok_baru.strip():
            updates.append("stok = %s")
            params.append(int(stok_baru))
        if satuan_baru.strip():
            updates.append("satuan = %s")
            params.append(satuan_baru)
            
        if updates:
            update_query += ", ".join(updates) + " WHERE id_produk = %s"
            params.append(id_produk)
            mycursor.execute(update_query, params)
        
        print("\n=== EDIT DATA DETAIL BARANG ===")
        print("Kosongkan field jika tidak ingin mengubah")
        merk_baru = input("Merk Baru: ")
        jenis_barang_baru = input("Jenis Barang Baru: ")
        bahan_baru = input("Bahan Baru: ")
        warna_baru = input("Warna Baru: ")
        ukuran_baru = input("Ukuran Baru: ")
        
        mycursor.execute("SELECT produk_id FROM detail_barang_non_obat WHERE produk_id = %s", (id_produk,))
        existing_detail = mycursor.fetchone()
        
        if existing_detail:
            detail_updates = []
            detail_params = []
            
            if merk_baru.strip():
                detail_updates.append("merk = %s")
                detail_params.append(merk_baru)
            if jenis_barang_baru.strip():
                detail_updates.append("jenis_barang = %s")
                detail_params.append(jenis_barang_baru)
            if bahan_baru.strip():
                detail_updates.append("bahan = %s")
                detail_params.append(bahan_baru)
            if warna_baru.strip():
                detail_updates.append("warna = %s")
                detail_params.append(warna_baru)
            if ukuran_baru.strip():
                detail_updates.append("ukuran = %s")
                detail_params.append(ukuran_baru)
            
            if detail_updates:
                update_detail_query = f"UPDATE detail_barang_non_obat SET {', '.join(detail_updates)} WHERE produk_id = %s"
                detail_params.append(id_produk)
                mycursor.execute(update_detail_query, detail_params)
        else:
            if any([merk_baru.strip(), jenis_barang_baru.strip(), bahan_baru.strip(), warna_baru.strip(), ukuran_baru.strip()]):
                mycursor.execute("""
                    INSERT INTO detail_barang_non_obat (produk_id, merk, jenis_barang, bahan, warna, ukuran)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (id_produk, merk_baru or None, jenis_barang_baru or None, bahan_baru or None, warna_baru or None, ukuran_baru or None))
        
        conn.commit()
        print("Data barang non obat berhasil diupdate!")
            
    except Exception as e:
        conn.rollback()
        print(f"Gagal mengedit barang: {e}")

def hapus_barang_non_obat():
    print("\n=== HAPUS BARANG NON OBAT ===")
    lihat_semua_barang_non_obat()
    
    try:
        id_produk = int(input("\nMasukkan ID Barang yang akan dihapus: "))
        
        konfirmasi = input("Apakah Anda yakin ingin menghapus barang ini? (y/n): ").lower()
        if konfirmasi != 'y':
            print("Penghapusan dibatalkan.")
            return
        
        mycursor.execute("DELETE FROM produk WHERE id_produk = %s", (id_produk,))
        conn.commit()
        print("Barang non obat berhasil dihapus!")
        
    except Exception as e:
        conn.rollback()
        print(f"Gagal menghapus barang: {e}")

def lihat_detail_barang_non_obat():
    print("\n=== LIHAT DETAIL BARANG NON OBAT ===")
    try:
        id_produk = int(input("Masukkan ID Barang: "))
        
        mycursor.execute("""
            SELECT p.nama_produk, p.harga, p.stok, p.satuan,
                   d.merk, d.jenis_barang, d.bahan, d.warna, d.ukuran
            FROM produk p
            LEFT JOIN detail_barang_non_obat d ON p.id_produk = d.produk_id
            WHERE p.id_produk = %s AND p.jenis_produk = 'Barang Non-Obat'
        """, (id_produk,))
        detail = mycursor.fetchone()
        
        if detail:
            print(f"\n=== DETAIL BARANG NON OBAT ===")
            print(f"Nama: {detail[0]}")
            print(f"Harga: Rp{detail[1]:,.2f}")
            print(f"Stok: {detail[2]}")
            print(f"Satuan: {detail[3] or 'Tidak tercantum'}")
            print(f"Merk: {detail[4] or 'Tidak tercantum'}")
            print(f"Jenis Barang: {detail[5] or 'Tidak tercantum'}")
            print(f"Bahan: {detail[6] or 'Tidak tercantum'}")
            print(f"Warna: {detail[7] or 'Tidak tercantum'}")
            print(f"Ukuran: {detail[8] or 'Tidak tercantum'}")
        else:
            print("Barang tidak ditemukan!")
            
    except ValueError:
        print("ID harus berupa angka!")
    except Exception as e:
        print(f"Error: {e}")
        conn.rollback()

# ==================== FUNGSI TRANSAKSI ====================
def lihat_riwayat_transaksi():
    print("\n=== RIWAYAT TRANSAKSI ===")
    try:
        mycursor.execute("""
            SELECT t.id_transaksi, t.tanggal_transaksi, t.total_harga, t.status_transaksi,
                   k.nama_kasir
            FROM transaksi t
            JOIN kasir k ON t.kasir_id = k.id_kasir
            ORDER BY t.tanggal_transaksi DESC
            LIMIT 10
        """)
        transaksi = mycursor.fetchall()
        
        if transaksi:
            headers = ["ID Transaksi", "Tanggal", "Total Harga", "Status", "Kasir"]
            print(tabulate(transaksi, headers=headers, tablefmt="fancy_grid"))
        else:
            print("Belum ada transaksi")
    except Exception as e:
        print(f"Error: {e}")
        conn.rollback()

def buat_transaksi():
    print("\n=== TRANSAKSI PENJUALAN BARU ===")
    
    # VALIDASI ROLE - HANYA KASIR YANG BISA
    if role_user != 'kasir':
        print("ERROR: Hanya kasir yang dapat membuat transaksi penjualan!")
        print(f"Role Anda saat ini: {role_user}")
        input("\nTekan Enter untuk melanjutkan...")
        return
    
    try:
        items = []
        total_harga = 0
        
        while True:
            print("\nPilih jenis item:")
            print("1. Obat")
            print("2. Barang Non Obat")
            print("0. Selesai")
            
            pilihan = input("Pilihan: ")
            
            if pilihan == '0':
                break
            elif pilihan == '1':
                lihat_stok_obat()
                id_produk = int(input("\nID Produk: "))
                quantity = int(input("Jumlah: "))
                
                mycursor.execute("SELECT stok, harga, nama_produk FROM produk WHERE id_produk = %s AND jenis_produk = 'Obat'", (id_produk,))
                result = mycursor.fetchone()
                
                if not result:
                    print("Obat tidak ditemukan!")
                    continue
                    
                stok, harga, nama_produk = result
                if stok < quantity:
                    print(f"Stok tidak mencukupi! Stok tersedia: {stok}")
                    continue
                
                items.append((id_produk, quantity, harga, nama_produk))
                total_harga += harga * quantity
                print(f"Ditambahkan: {nama_produk} x{quantity} = Rp{harga * quantity:,}")
                
            elif pilihan == '2':
                lihat_stok_barang_non_obat()
                id_produk = int(input("\nID Produk: "))
                quantity = int(input("Jumlah: "))
                
                mycursor.execute("SELECT stok, harga, nama_produk FROM produk WHERE id_produk = %s AND jenis_produk = 'Barang Non-Obat'", (id_produk,))
                result = mycursor.fetchone()
                
                if not result:
                    print("Barang tidak ditemukan!")
                    continue
                    
                stok, harga, nama_produk = result
                if stok < quantity:
                    print(f"Stok tidak mencukupi! Stok tersedia: {stok}")
                    continue
                
                items.append((id_produk, quantity, harga, nama_produk))
                total_harga += harga * quantity
                print(f"Ditambahkan: {nama_produk} x{quantity} = Rp{harga * quantity:,}")
        
        if not items:
            print("Tidak ada item dalam transaksi!")
            return
        
        print(f"\nTOTAL HARGA: Rp{total_harga:,.2f}")
        catatan = input("Catatan (opsional): ")
        konfirmasi = input("\nKonfirmasi transaksi? (y/n): ").lower()
        
        if konfirmasi == 'y':
            mycursor.execute("""
                INSERT INTO transaksi (total_harga, status_transaksi, kasir_id, catatan)
                VALUES (%s, 'Selesai', %s, %s)
                RETURNING id_transaksi
            """, (total_harga, pk_user_recent, catatan))
            id_transaksi = mycursor.fetchone()[0]
            
            for item in items:
                id_produk, quantity, harga, nama = item
                
                mycursor.execute("""
                    INSERT INTO detail_transaksi (transaksi_id, produk_id, quantity, harga_satuan, subtotal)
                    VALUES (%s, %s, %s, %s, %s)
                """, (id_transaksi, id_produk, quantity, harga, harga * quantity))
                
                mycursor.execute("UPDATE produk SET stok = stok - %s WHERE id_produk = %s", (quantity, id_produk))
            
            conn.commit()
            print(f"\nTransaksi berhasil! ID Transaksi: {id_transaksi}")
            
    except Exception as e:
        conn.rollback()
        print(f"Transaksi gagal: {e}")

# ==================== FUNGSI SUPPLIER ====================
def lihat_supplier():
    print("\n=== DAFTAR SUPPLIER ===")
    try:
        mycursor.execute("""
            SELECT s.id_supplier, s.nama_supplier, s.jenis_supplier, s.kontak,
                   a.jalan, kec.nama_kecamatan, kab.nama_kabupaten, prov.nama_provinsi
            FROM supplier s
            LEFT JOIN alamat a ON s.alamat_id = a.id_alamat
            LEFT JOIN kecamatan kec ON a.kecamatan_id = kec.id_kecamatan
            LEFT JOIN kabupaten kab ON kec.kabupaten_id = kab.id_kabupaten
            LEFT JOIN provinsi prov ON kab.provinsi_id = prov.id_provinsi
            ORDER BY s.nama_supplier
        """)
        supplier = mycursor.fetchall()
        
        if supplier:
            headers = ["ID", "Nama Supplier", "Jenis", "Kontak", "Alamat"]
            formatted_supplier = []
            for s in supplier:
                alamat = f"{s[4] or ''}, {s[5] or ''}, {s[6] or ''}, {s[7] or ''}"
                formatted_supplier.append([s[0], s[1], s[2], s[3], alamat])
            
            print(tabulate(formatted_supplier, headers=headers, tablefmt="fancy_grid"))
        else:
            print("Tidak ada data supplier")
    except Exception as e:
        print(f"Error: {e}")
        conn.rollback()

# ==================== FUNGSI PEMBELIAN SUPPLIER ====================
def buat_order_baru():
    print("\n=== BUAT ORDER BARU ===")
    
    try:
        lihat_supplier()
        id_supplier = int(input("\nPilih ID Supplier: "))
        
        mycursor.execute("SELECT EXISTS(SELECT 1 FROM supplier WHERE id_supplier = %s)", (id_supplier,))
        if not mycursor.fetchone()[0]:
            print("Supplier tidak ditemukan!")
            return
        
        items = []
        total_order = 0
        
        print("\n=== TAMBAH ITEM KE ORDER ===")
        while True:
            print("\nPilih jenis item:")
            print("1. Obat")
            print("2. Barang Non Obat")
            print("0. Selesai")
            
            pilihan = input("Pilihan: ")
            
            if pilihan == '0':
                break
            elif pilihan == '1':
                lihat_semua_obat()
                id_produk = int(input("\nID Produk: "))
                quantity = int(input("Jumlah: "))
                harga_beli = float(input("Harga Beli per item: "))
                
                mycursor.execute("SELECT nama_produk FROM produk WHERE id_produk = %s", (id_produk,))
                result = mycursor.fetchone()
                
                if not result:
                    print("Produk tidak ditemukan!")
                    continue
                
                nama_produk = result[0]
                items.append((id_produk, quantity, harga_beli, nama_produk))
                total_order += harga_beli * quantity
                print(f"Ditambahkan: {nama_produk} x{quantity} = Rp{harga_beli * quantity:,}")
                
            elif pilihan == '2':
                lihat_semua_barang_non_obat()
                id_produk = int(input("\nID Produk: "))
                quantity = int(input("Jumlah: "))
                harga_beli = float(input("Harga Beli per item: "))
                
                mycursor.execute("SELECT nama_produk FROM produk WHERE id_produk = %s", (id_produk,))
                result = mycursor.fetchone()
                
                if not result:
                    print("Produk tidak ditemukan!")
                    continue
                
                nama_produk = result[0]
                items.append((id_produk, quantity, harga_beli, nama_produk))
                total_order += harga_beli * quantity
                print(f"Ditambahkan: {nama_produk} x{quantity} = Rp{harga_beli * quantity:,}")
        
        if not items:
            print("Tidak ada item dalam order!")
            return
        
        print(f"\nTOTAL ORDER: Rp{total_order:,.2f}")
        total_pembayaran = float(input("Total Pembayaran: Rp"))
        catatan = input("Catatan (opsional): ")
        
        konfirmasi = input("\nKonfirmasi order? (y/n): ").lower()
        
        if konfirmasi == 'y':
            mycursor.execute("""
                INSERT INTO order_supplier (tanggal_order, total_order, total_pembayaran, 
                                          status_order, supplier_id, admin_id, catatan)
                VALUES (CURRENT_DATE, %s, %s, 'Menunggu', %s, %s, %s)
                RETURNING id_order
            """, (total_order, total_pembayaran, id_supplier, pk_user_recent, catatan))
            id_order = mycursor.fetchone()[0]
            
            for item in items:
                id_produk, quantity, harga_beli, nama = item
                
                mycursor.execute("""
                    INSERT INTO detail_order (order_id, produk_id, quantity, harga_satuan, subtotal)
                    VALUES (%s, %s, %s, %s, %s)
                """, (id_order, id_produk, quantity, harga_beli, harga_beli * quantity))
            
            conn.commit()
            print(f"\nOrder berhasil dibuat! ID Order: {id_order}")
            
    except Exception as e:
        conn.rollback()
        print(f"Gagal membuat order: {e}")

def lihat_riwayat_order():
    print("\n=== RIWAYAT ORDER ===")
    try:
        mycursor.execute("""
            SELECT os.id_order, os.tanggal_order, os.total_order, os.total_pembayaran,
                   s.nama_supplier, a.nama_admin, os.status_order
            FROM order_supplier os
            JOIN supplier s ON os.supplier_id = s.id_supplier
            JOIN admin a ON os.admin_id = a.id_admin
            ORDER BY os.tanggal_order DESC
        """)
        orders = mycursor.fetchall()
        
        if orders:
            headers = ["ID Order", "Tanggal", "Total Order", "Total Bayar", "Supplier", "Admin", "Status"]
            print(tabulate(orders, headers=headers, tablefmt="fancy_grid"))
        else:
            print("Belum ada data order")
    except Exception as e:
        print(f"Error: {e}")
        conn.rollback()

def cari_order():
    print("\n=== CARI ORDER ===")
    keyword = input("Masukkan ID Order atau Nama Supplier: ")
    
    try:
        mycursor.execute("""
            SELECT os.id_order, os.tanggal_order, os.total_order, os.total_pembayaran,
                   s.nama_supplier, a.nama_admin, os.status_order
            FROM order_supplier os
            JOIN supplier s ON os.supplier_id = s.id_supplier
            JOIN admin a ON os.admin_id = a.id_admin
            WHERE os.id_order::TEXT LIKE %s OR s.nama_supplier ILIKE %s
            ORDER BY os.tanggal_order DESC
        """, (f'%{keyword}%', f'%{keyword}%'))
        orders = mycursor.fetchall()
        
        if orders:
            headers = ["ID Order", "Tanggal", "Total Order", "Total Bayar", "Supplier", "Admin", "Status"]
            print(tabulate(orders, headers=headers, tablefmt="fancy_grid"))
        else:
            print(f"Tidak ditemukan order dengan kata kunci '{keyword}'")
    except Exception as e:
        print(f"Error: {e}")
        conn.rollback()

def detail_order():
    print("\n=== DETAIL ORDER ===")
    
    try:
        id_order = int(input("Masukkan ID Order: "))
        
        mycursor.execute("""
            SELECT p.nama_produk, do.quantity, do.harga_satuan, do.subtotal
            FROM detail_order do
            JOIN produk p ON do.produk_id = p.id_produk
            WHERE do.order_id = %s
        """, (id_order,))
        detail = mycursor.fetchall()
        
        if detail:
            headers = ["Nama Produk", "Quantity", "Harga Satuan", "Subtotal"]
            print(tabulate(detail, headers=headers, tablefmt="fancy_grid"))
            
            mycursor.execute("""
                SELECT os.tanggal_order, os.total_order, s.nama_supplier, 
                       a.nama_admin, os.status_order, os.catatan
                FROM order_supplier os
                JOIN supplier s ON os.supplier_id = s.id_supplier
                JOIN admin a ON os.admin_id = a.id_admin
                WHERE os.id_order = %s
            """, (id_order,))
            order_info = mycursor.fetchone()
            
            if order_info:
                print(f"\n=== INFORMASI ORDER ===")
                print(f"Tanggal Order: {order_info[0]}")
                print(f"Total Order: Rp{order_info[1]:,.2f}")
                print(f"Supplier: {order_info[2]}")
                print(f"Admin: {order_info[3]}")
                print(f"Status: {order_info[4]}")
                if order_info[5]:
                    print(f"Catatan: {order_info[5]}")
        else:
            print("Detail order tidak ditemukan!")
            
    except ValueError:
        print("ID harus berupa angka!")
    except Exception as e:
        print(f"Error: {e}")
        conn.rollback()

# ==================== FUNGSI PENERIMAAN BARANG ====================
def terima_barang_supplier():
    print("\n=== TERIMA BARANG DARI SUPPLIER ===")
    
    try:
        conn.rollback()
        
        mycursor.execute("""
            SELECT os.id_order, os.tanggal_order, s.nama_supplier, 
                   os.total_order, os.status_order, a.nama_admin
            FROM order_supplier os
            JOIN supplier s ON os.supplier_id = s.id_supplier
            JOIN admin a ON os.admin_id = a.id_admin
            WHERE os.status_order IN ('Diproses', 'Dikirim')
            ORDER BY os.tanggal_order
        """)
        orders = mycursor.fetchall()
        
        if not orders:
            print("Tidak ada order yang menunggu penerimaan!")
            return
        
        headers = ["ID Order", "Tanggal Order", "Supplier", "Total Order", "Status", "Admin Pembuat"]
        print(tabulate(orders, headers=headers, tablefmt="fancy_grid"))
        
        id_order = int(input("\nMasukkan ID Order: "))
        
        mycursor.execute("""
            SELECT status_order, supplier_id 
            FROM order_supplier 
            WHERE id_order = %s
        """, (id_order,))
        order_info = mycursor.fetchone()
        
        if not order_info:
            print("Order tidak ditemukan!")
            return
            
        if order_info[0] not in ['Diproses', 'Dikirim']:
            print(f"Order tidak bisa diterima karena statusnya '{order_info[0]}'")
            print("Hanya order dengan status 'Diproses' atau 'Dikirim' yang bisa diterima")
            return
        
        mycursor.execute("""
            SELECT det_ord.produk_id, p.nama_produk, det_ord.quantity, det_ord.harga_satuan, p.jenis_produk
            FROM detail_order det_ord
            JOIN produk p ON det_ord.produk_id = p.id_produk
            WHERE det_ord.order_id = %s
        """, (id_order,))
        detail_order = mycursor.fetchall()
        
        if not detail_order:
            print("Detail order tidak ditemukan!")
            return
        
        headers = ["ID Produk", "Nama Item", "Quantity Dipesan", "Harga Satuan", "Jenis"]
        print("\n=== DETAIL ORDER ===")
        print(tabulate(detail_order, headers=headers, tablefmt="fancy_grid"))
        
        print("\n=== DATA PENERIMAAN ===")
        nomor_surat_jalan = kekosongan('Nomor Surat Jalan')
        catatan = input("Catatan (opsional): ")
        
        print(f"\nAdmin yang bertugas: {nama_user} (ID: {pk_user_recent})")
        konfirmasi = input("Konfirmasi penerimaan barang? (y/n): ").lower()
        
        if konfirmasi != 'y':
            print("Penerimaan dibatalkan.")
            return
        
        mycursor.execute("""
            INSERT INTO penerimaan_barang (tanggal_terima, nomor_surat_jalan, status_penerimaan, 
                                         order_id, admin_id, catatan)
            VALUES (CURRENT_DATE, %s, 'Diterima', %s, %s, %s)
            RETURNING id_penerimaan
        """, (nomor_surat_jalan, id_order, pk_user_recent, catatan))
        id_penerimaan = mycursor.fetchone()[0]
        
        print("\n=== DETAIL PENERIMAAN BARANG ===")
        for item in detail_order:
            id_produk, nama_item, quantity_dipesan, harga_satuan, jenis_produk = item
            print(f"\nItem: {nama_item} (ID: {id_produk})")
            print(f"Dipesan: {quantity_dipesan}")
            
            while True:
                try:
                    quantity_diterima = int(input("Quantity yang diterima: "))
                    if quantity_diterima < 0:
                        print("Quantity tidak boleh negatif!")
                        continue
                    if quantity_diterima > quantity_dipesan * 1.5:
                        print(f"Peringatan: Quantity diterima ({quantity_diterima}) jauh melebihi pesanan ({quantity_dipesan})")
                        konfirmasi_qty = input("Apakah Anda yakin? (y/n): ").lower()
                        if konfirmasi_qty != 'y':
                            continue
                    break
                except ValueError:
                    print("Input harus berupa angka!")
            
            tanggal_kadaluarsa = None
            nomor_batch = None
            
            if jenis_produk == 'Obat':
                input_tanggal = input("Tanggal kadaluarsa (YYYY-MM-DD, kosongkan jika tidak ada): ")
                if input_tanggal.strip():
                    try:
                        datetime.strptime(input_tanggal, '%Y-%m-%d')
                        tanggal_kadaluarsa = input_tanggal
                    except ValueError:
                        print("Format tanggal salah! Menggunakan NULL")
                        tanggal_kadaluarsa = None
                else:
                    tanggal_kadaluarsa = None
                
                input_batch = input("Nomor batch (kosongkan jika tidak ada): ")
                if input_batch.strip():
                    nomor_batch = input_batch
                else:
                    nomor_batch = None
            
            mycursor.execute("""
                INSERT INTO detail_penerimaan (penerimaan_id, produk_id, quantity_diterima, 
                                             harga_beli_satuan, tanggal_kadaluarsa, nomor_batch)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (id_penerimaan, id_produk, quantity_diterima, harga_satuan, 
                 tanggal_kadaluarsa, nomor_batch))
            
            mycursor.execute("UPDATE produk SET stok = stok + %s WHERE id_produk = %s", 
                           (quantity_diterima, id_produk))
            
            print(f"Berhasil: {nama_item}: {quantity_diterima} diterima")
        
        mycursor.execute("""
            UPDATE order_supplier 
            SET status_order = 'Selesai' 
            WHERE id_order = %s
        """, (id_order,))
        
        conn.commit()
        print(f"\nPenerimaan barang berhasil!")
        print(f"ID Penerimaan: {id_penerimaan}")
        print(f"No. Surat Jalan: {nomor_surat_jalan}")
        print(f"Order ID: {id_order}")
        
    except Exception as e:
        conn.rollback()
        print(f"Gagal menerima barang: {e}")
        import traceback
        traceback.print_exc()

def lihat_riwayat_penerimaan():
    print("\n=== RIWAYAT PENERIMAAN ===")
    try:
        mycursor.execute("""
            SELECT pb.id_penerimaan, pb.tanggal_terima, pb.nomor_surat_jalan, pb.status_penerimaan,
                   s.nama_supplier, a.nama_admin
            FROM penerimaan_barang pb
            JOIN order_supplier os ON pb.order_id = os.id_order
            JOIN supplier s ON os.supplier_id = s.id_supplier
            JOIN admin a ON pb.admin_id = a.id_admin
            ORDER BY pb.tanggal_terima DESC
        """)
        penerimaan = mycursor.fetchall()
        
        if penerimaan:
            headers = ["ID Penerimaan", "Tanggal", "No Surat Jalan", "Status", "Supplier", "Admin"]
            print(tabulate(penerimaan, headers=headers, tablefmt="fancy_grid"))
        else:
            print("Belum ada data penerimaan")
    except Exception as e:
        print(f"Error: {e}")
        conn.rollback()

def cari_penerimaan():
    print("\n=== CARI PENERIMAAN ===")
    keyword = input("Masukkan ID Penerimaan atau No Surat Jalan: ")
    
    try:
        mycursor.execute("""
            SELECT pb.id_penerimaan, pb.tanggal_terima, pb.nomor_surat_jalan, pb.status_penerimaan,
                   s.nama_supplier, a.nama_admin
            FROM penerimaan_barang pb
            JOIN order_supplier os ON pb.order_id = os.id_order
            JOIN supplier s ON os.supplier_id = s.id_supplier
            JOIN admin a ON pb.admin_id = a.id_admin
            WHERE pb.id_penerimaan::TEXT LIKE %s OR pb.nomor_surat_jalan ILIKE %s
            ORDER BY pb.tanggal_terima DESC
        """, (f'%{keyword}%', f'%{keyword}%'))
        penerimaan = mycursor.fetchall()
        
        if penerimaan:
            headers = ["ID Penerimaan", "Tanggal", "No Surat Jalan", "Status", "Supplier", "Admin"]
            print(tabulate(penerimaan, headers=headers, tablefmt="fancy_grid"))
        else:
            print(f"Tidak ditemukan penerimaan dengan kata kunci '{keyword}'")
    except Exception as e:
        print(f"Error: {e}")
        conn.rollback()

# ==================== FUNGSI LAPORAN ====================
def laporan_penjualan():
    print("\n=== LAPORAN PENJUALAN ===")
    try:
        mycursor.execute("""
            SELECT 
                COUNT(*) as total_transaksi,
                SUM(total_harga) as total_penjualan,
                AVG(total_harga) as rata_rata_transaksi
            FROM transaksi 
            WHERE status_transaksi = 'Selesai'
        """)
        laporan = mycursor.fetchone()
        
        if laporan[0]:
            print(f"Total Transaksi: {laporan[0]}")
            print(f"Total Penjualan: Rp{laporan[1]:,.2f}")
            print(f"Rata-rata Transaksi: Rp{laporan[2]:,.2f}")
        else:
            print("Belum ada data penjualan")
    except Exception as e:
        print(f"Error: {e}")
        conn.rollback()

def laporan_pembelian_supplier():
    print("\n=== LAPORAN PEMBELIAN DARI SUPPLIER ===")
    try:
        mycursor.execute("""
            SELECT 
                COUNT(*) as total_pembelian,
                SUM(total_order) as total_nilai_pembelian,
                AVG(total_order) as rata_rata_pembelian
            FROM order_supplier
        """)
        laporan = mycursor.fetchone()
        
        if laporan[0]:
            print("=== RINGKASAN PEMBELIAN ===")
            print(f"Total Pembelian: {laporan[0]}")
            print(f"Total Nilai Pembelian: Rp{laporan[1]:,.2f}")
            print(f"Rata-rata Pembelian: Rp{laporan[2]:,.2f}")
            
            print("\n=== PEMBELIAN PER SUPPLIER ===")
            mycursor.execute("""
                SELECT s.nama_supplier, COUNT(*) as jumlah_order, SUM(os.total_order) as total_pembelian
                FROM order_supplier os
                JOIN supplier s ON os.supplier_id = s.id_supplier
                GROUP BY s.nama_supplier
                ORDER BY total_pembelian DESC
            """)
            pembelian_supplier = mycursor.fetchall()
            
            if pembelian_supplier:
                headers = ["Supplier", "Jumlah Order", "Total Pembelian"]
                print(tabulate(pembelian_supplier, headers=headers, tablefmt="fancy_grid"))
        else:
            print("Belum ada data pembelian")
    except Exception as e:
        print(f"Error: {e}")
        conn.rollback()

def laporan_stok_obat():
    print("\n=== LAPORAN STOK OBAT ===")
    try:
        mycursor.execute("""
            SELECT 
                COUNT(*) as total_obat,
                SUM(stok) as total_stok,
                SUM(harga * stok) as nilai_stok
            FROM produk
            WHERE jenis_produk = 'Obat'
        """)
        laporan = mycursor.fetchone()
        
        if laporan:
            print(f"Total Jenis Obat: {laporan[0]}")
            print(f"Total Stok Obat: {laporan[1]}")
            print(f"Nilai Total Stok: Rp{laporan[2]:,.2f}")
            
            mycursor.execute("""
                SELECT nama_produk, stok 
                FROM produk 
                WHERE jenis_produk = 'Obat' AND stok < 10 
                ORDER BY stok ASC
            """)
            stok_rendah = mycursor.fetchall()
            if stok_rendah:
                print("\nObat dengan Stok Rendah (<10):")
                headers = ["Nama Obat", "Stok"]
                print(tabulate(stok_rendah, headers=headers, tablefmt="fancy_grid"))
        else:
            print("Tidak ada data obat")
    except Exception as e:
        print(f"Error: {e}")
        conn.rollback()

def laporan_stok_barang_non_obat():
    print("\n=== LAPORAN STOK BARANG NON OBAT ===")
    try:
        mycursor.execute("""
            SELECT 
                COUNT(*) as total_barang,
                SUM(stok) as total_stok,
                SUM(harga * stok) as nilai_stok
            FROM produk
            WHERE jenis_produk = 'Barang Non-Obat'
        """)
        laporan = mycursor.fetchone()
        
        if laporan:
            print(f"Total Jenis Barang: {laporan[0]}")
            print(f"Total Stok Barang: {laporan[1]}")
            print(f"Nilai Total Stok: Rp{laporan[2]:,.2f}")
        else:
            print("Tidak ada data barang non obat")
    except Exception as e:
        print(f"Error: {e}")
        conn.rollback()

def laporan_penerimaan():
    print("\n=== LAPORAN PENERIMAAN BARANG ===")
    try:
        mycursor.execute("""
            SELECT 
                COUNT(*) as total_penerimaan,
                SUM(d.quantity_diterima) as total_item_diterima,
                AVG(d.quantity_diterima) as rata_item_per_penerimaan
            FROM penerimaan_barang pb
            JOIN detail_penerimaan d ON pb.id_penerimaan = d.penerimaan_id
        """)
        laporan = mycursor.fetchone()
        
        if laporan[0]:
            print("=== RINGKASAN PENERIMAAN ===")
            print(f"Total Penerimaan: {laporan[0]}")
            print(f"Total Item Diterima: {laporan[1]}")
            print(f"Rata-rata Item per Penerimaan: {laporan[2]:.1f}")
            
            print("\n=== PENERIMAAN PER SUPPLIER ===")
            mycursor.execute("""
                SELECT s.nama_supplier, COUNT(pb.id_penerimaan) as jumlah_penerimaan,
                       SUM(d.quantity_diterima) as total_item_diterima
                FROM penerimaan_barang pb
                JOIN order_supplier os ON pb.order_id = os.id_order
                JOIN supplier s ON os.supplier_id = s.id_supplier
                JOIN detail_penerimaan d ON pb.id_penerimaan = d.penerimaan_id
                GROUP BY s.nama_supplier
                ORDER BY total_item_diterima DESC
            """)
            penerimaan_supplier = mycursor.fetchall()
            
            if penerimaan_supplier:
                headers = ["Supplier", "Jumlah Penerimaan", "Total Item Diterima"]
                print(tabulate(penerimaan_supplier, headers=headers, tablefmt="fancy_grid"))
        else:
            print("Belum ada data penerimaan")
    except Exception as e:
        print(f"Error: {e}")
        conn.rollback()

# ==================== FUNGSI MANAJEMEN OBAT ====================
def tambah_obat():
    print("\n=== TAMBAH OBAT BARU ===")
    
    try:
        nama_obat = kekosongan('Nama Obat')
        harga = float(kekosongan('Harga'))
        stok = int(kekosongan('Stok'))
        
        mycursor.execute("SELECT id_kategori, jenis_obat FROM kategori")
        kategori = mycursor.fetchall()
        print("\nKategori yang tersedia:")
        for kat in kategori:
            print(f"{kat[0]}. {kat[1]}")
        
        id_kategori = int(input("\nPilih ID Kategori: "))
        satuan = input("Satuan (kosongkan jika tidak ada): ")
        
        mycursor.execute("""
            INSERT INTO produk (nama_produk, jenis_produk, harga, stok, kategori_id, satuan)
            VALUES (%s, 'Obat', %s, %s, %s, %s)
            RETURNING id_produk
        """, (nama_obat, harga, stok, id_kategori, satuan or None))
        id_produk_baru = mycursor.fetchone()[0]
        
        print("\n=== DATA DETAIL OBAT ===")
        komposisi = input("Komposisi (kosongkan jika tidak ada): ")
        dosis = input("Dosis (kosongkan jika tidak ada): ")
        bentuk_sediaan = input("Bentuk Sediaan (kosongkan jika tidak ada): ")
        aturan_pakai = input("Aturan Pakai (kosongkan jika tidak ada): ")
        efek_samping = input("Efek Samping (kosongkan jika tidak ada): ")
        
        input_tanggal = input("Tanggal Kadaluarsa (YYYY-MM-DD, kosongkan jika tidak ada): ")
        if input_tanggal.strip():
            try:
                datetime.strptime(input_tanggal, '%Y-%m-%d')
                tanggal_kadaluarsa = input_tanggal
            except ValueError:
                print("Format tanggal salah! Menggunakan NULL")
                tanggal_kadaluarsa = None
        else:
            tanggal_kadaluarsa = None
        
        input_batch = input("Nomor Batch (kosongkan jika tidak ada): ")
        nomor_batch = input_batch if input_batch.strip() else None
        
        komposisi_val = komposisi if komposisi.strip() else None
        dosis_val = dosis if dosis.strip() else None
        bentuk_sediaan_val = bentuk_sediaan if bentuk_sediaan.strip() else None
        aturan_pakai_val = aturan_pakai if aturan_pakai.strip() else None
        efek_samping_val = efek_samping if efek_samping.strip() else None
        
        if any([komposisi_val, dosis_val, bentuk_sediaan_val, 
                aturan_pakai_val, efek_samping_val, 
                tanggal_kadaluarsa, nomor_batch]):
            mycursor.execute("""
                INSERT INTO detail_obat (produk_id, komposisi, dosis, bentuk_sediaan, 
                                       aturan_pakai, efek_samping, tanggal_kadaluarsa, nomor_batch)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, (id_produk_baru, komposisi_val, dosis_val, bentuk_sediaan_val,
                 aturan_pakai_val, efek_samping_val, 
                 tanggal_kadaluarsa, nomor_batch))
        
        conn.commit()
        print("Obat berhasil ditambahkan dengan data lengkap!")
        
    except Exception as e:
        conn.rollback()
        print(f"Gagal menambah obat: {e}")

def edit_obat():
    print("\n=== EDIT OBAT ===")
    lihat_semua_obat()
    
    try:
        id_produk = int(input("\nMasukkan ID Obat yang akan diedit: "))
        
        mycursor.execute("SELECT EXISTS(SELECT 1 FROM produk WHERE id_produk = %s AND jenis_produk = 'Obat')", (id_produk,))
        if not mycursor.fetchone()[0]:
            print("Obat tidak ditemukan!")
            return
        
        print("\n=== EDIT DATA DASAR OBAT ===")
        print("Kosongkan field jika tidak ingin mengubah")
        nama_baru = input("Nama Obat Baru: ")
        harga_baru = input("Harga Baru: ")
        stok_baru = input("Stok Baru: ")
        satuan_baru = input("Satuan Baru: ")
        
        update_query = "UPDATE produk SET "
        updates = []
        params = []
        
        if nama_baru.strip():
            updates.append("nama_produk = %s")
            params.append(nama_baru)
        if harga_baru.strip():
            updates.append("harga = %s")
            params.append(float(harga_baru))
        if stok_baru.strip():
            updates.append("stok = %s")
            params.append(int(stok_baru))
        if satuan_baru.strip():
            updates.append("satuan = %s")
            params.append(satuan_baru)
            
        if updates:
            update_query += ", ".join(updates) + " WHERE id_produk = %s"
            params.append(id_produk)
            mycursor.execute(update_query, params)
        
        print("\n=== EDIT DATA DETAIL OBAT ===")
        print("Kosongkan field jika tidak ingin mengubah")
        komposisi_baru = input("Komposisi Baru: ")
        dosis_baru = input("Dosis Baru: ")
        bentuk_sediaan_baru = input("Bentuk Sediaan Baru: ")
        aturan_baru = input("Aturan Pakai Baru: ")
        efek_baru = input("Efek Samping Baru: ")
        
        kadaluarsa_baru_input = input("Tanggal Kadaluarsa Baru (YYYY-MM-DD, kosongkan jika tidak ada): ")
        if kadaluarsa_baru_input.strip():
            try:
                datetime.strptime(kadaluarsa_baru_input, '%Y-%m-%d')
                kadaluarsa_baru = kadaluarsa_baru_input
            except ValueError:
                print("Format tanggal salah! Menggunakan NULL")
                kadaluarsa_baru = None
        else:
            kadaluarsa_baru = None
        
        batch_baru_input = input("Nomor Batch Baru (kosongkan jika tidak ada): ")
        batch_baru = batch_baru_input if batch_baru_input.strip() else None
        
        komposisi_baru_val = komposisi_baru if komposisi_baru.strip() else None
        dosis_baru_val = dosis_baru if dosis_baru.strip() else None
        bentuk_sediaan_baru_val = bentuk_sediaan_baru if bentuk_sediaan_baru.strip() else None
        aturan_baru_val = aturan_baru if aturan_baru.strip() else None
        efek_baru_val = efek_baru if efek_baru.strip() else None
        
        mycursor.execute("SELECT produk_id FROM detail_obat WHERE produk_id = %s", (id_produk,))
        existing_detail = mycursor.fetchone()
        
        if existing_detail:
            detail_updates = []
            detail_params = []
            
            if komposisi_baru.strip():
                detail_updates.append("komposisi = %s")
                detail_params.append(komposisi_baru_val)
            if dosis_baru.strip():
                detail_updates.append("dosis = %s")
                detail_params.append(dosis_baru_val)
            if bentuk_sediaan_baru.strip():
                detail_updates.append("bentuk_sediaan = %s")
                detail_params.append(bentuk_sediaan_baru_val)
            if aturan_baru.strip():
                detail_updates.append("aturan_pakai = %s")
                detail_params.append(aturan_baru_val)
            if efek_baru.strip():
                detail_updates.append("efek_samping = %s")
                detail_params.append(efek_baru_val)
            if kadaluarsa_baru_input.strip():
                detail_updates.append("tanggal_kadaluarsa = %s")
                detail_params.append(kadaluarsa_baru)
            if batch_baru_input.strip():
                detail_updates.append("nomor_batch = %s")
                detail_params.append(batch_baru)
            
            if detail_updates:
                update_detail_query = f"UPDATE detail_obat SET {', '.join(detail_updates)} WHERE produk_id = %s"
                detail_params.append(id_produk)
                mycursor.execute(update_detail_query, detail_params)
        else:
            if any([komposisi_baru_val, dosis_baru_val, bentuk_sediaan_baru_val, 
                    aturan_baru_val, efek_baru_val, kadaluarsa_baru, batch_baru]):
                mycursor.execute("""
                    INSERT INTO detail_obat (produk_id, komposisi, dosis, bentuk_sediaan, 
                                           aturan_pakai, efek_samping, tanggal_kadaluarsa, nomor_batch)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """, (id_produk, komposisi_baru_val, dosis_baru_val, bentuk_sediaan_baru_val,
                     aturan_baru_val, efek_baru_val, 
                     kadaluarsa_baru, batch_baru))
        
        conn.commit()
        print("Data obat berhasil diupdate!")
            
    except Exception as e:
        conn.rollback()
        print(f"Gagal mengedit obat: {e}")

def hapus_obat():
    print("\n=== HAPUS OBAT ===")
    lihat_semua_obat()
    
    try:
        id_produk = int(input("\nMasukkan ID Obat yang akan dihapus: "))
        
        konfirmasi = input("Apakah Anda yakin ingin menghapus obat ini? (y/n): ").lower()
        if konfirmasi != 'y':
            print("Penghapusan dibatalkan.")
            return
        
        mycursor.execute("DELETE FROM produk WHERE id_produk = %s", (id_produk,))
        conn.commit()
        print("Obat berhasil dihapus!")
        
    except Exception as e:
        conn.rollback()
        print(f"Gagal menghapus obat: {e}")

def perbarui_detail_obat():
    print("\n=== PERBARUI DETAIL OBAT ===")
    lihat_semua_obat()
    
    try:
        id_produk = int(input("\nMasukkan ID Obat yang akan diperbarui detailnya: "))
        
        mycursor.execute("SELECT EXISTS(SELECT 1 FROM produk WHERE id_produk = %s AND jenis_produk = 'Obat')", (id_produk,))
        if not mycursor.fetchone()[0]:
            print("Obat tidak ditemukan!")
            return
        
        print("\n=== DATA DETAIL OBAT BARU ===")
        komposisi = input("Komposisi (kosongkan jika tidak ada): ")
        dosis = input("Dosis (kosongkan jika tidak ada): ")
        bentuk_sediaan = input("Bentuk Sediaan (kosongkan jika tidak ada): ")
        aturan_pakai = input("Aturan Pakai (kosongkan jika tidak ada): ")
        efek_samping = input("Efek Samping (kosongkan jika tidak ada): ")
        
        input_tanggal = input("Tanggal Kadaluarsa (YYYY-MM-DD, kosongkan jika tidak ada): ")
        if input_tanggal.strip():
            try:
                datetime.strptime(input_tanggal, '%Y-%m-%d')
                tanggal_kadaluarsa = input_tanggal
            except ValueError:
                print("Format tanggal salah! Menggunakan NULL")
                tanggal_kadaluarsa = None
        else:
            tanggal_kadaluarsa = None
        
        input_batch = input("Nomor Batch (kosongkan jika tidak ada): ")
        nomor_batch = input_batch if input_batch.strip() else None
        
        komposisi_val = komposisi if komposisi.strip() else None
        dosis_val = dosis if dosis.strip() else None
        bentuk_sediaan_val = bentuk_sediaan if bentuk_sediaan.strip() else None
        aturan_pakai_val = aturan_pakai if aturan_pakai.strip() else None
        efek_samping_val = efek_samping if efek_samping.strip() else None
        
        mycursor.execute("SELECT produk_id FROM detail_obat WHERE produk_id = %s", (id_produk,))
        existing_detail = mycursor.fetchone()
        
        if existing_detail:
            mycursor.execute("""
                UPDATE detail_obat 
                SET komposisi = %s, dosis = %s, bentuk_sediaan = %s, 
                    aturan_pakai = %s, efek_samping = %s, 
                    tanggal_kadaluarsa = %s, nomor_batch = %s
                WHERE produk_id = %s
            """, (komposisi_val, dosis_val, bentuk_sediaan_val,
                 aturan_pakai_val, efek_samping_val,
                 tanggal_kadaluarsa, nomor_batch, id_produk))
        else:
            if any([komposisi_val, dosis_val, bentuk_sediaan_val, 
                    aturan_pakai_val, efek_samping_val, 
                    tanggal_kadaluarsa, nomor_batch]):
                mycursor.execute("""
                    INSERT INTO detail_obat (produk_id, komposisi, dosis, bentuk_sediaan, 
                                           aturan_pakai, efek_samping, tanggal_kadaluarsa, nomor_batch)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """, (id_produk, komposisi_val, dosis_val, bentuk_sediaan_val,
                     aturan_pakai_val, efek_samping_val,
                     tanggal_kadaluarsa, nomor_batch))
        
        conn.commit()
        print("Detail obat berhasil diperbarui!")
        
    except Exception as e:
        conn.rollback()
        print(f"Gagal memperbarui detail obat: {e}")

# ==================== FUNGSI RETUR KE SUPPLIER ====================
def buat_retur_ke_supplier():
    print("\n=== BUAT RETUR KE SUPPLIER ===")
    
    try:
        mycursor.execute("""
            SELECT pb.id_penerimaan, pb.tanggal_terima, pb.nomor_surat_jalan,
                   s.nama_supplier, pb.status_penerimaan
            FROM penerimaan_barang pb
            JOIN order_supplier os ON pb.order_id = os.id_order
            JOIN supplier s ON os.supplier_id = s.id_supplier
            WHERE pb.status_penerimaan = 'Diterima'
            ORDER BY pb.tanggal_terima DESC
            LIMIT 5
        """)
        penerimaan = mycursor.fetchall()
        
        if not penerimaan:
            print("Belum ada penerimaan barang yang bisa diretur!")
            return
        
        headers = ["ID Penerimaan", "Tanggal", "No Surat Jalan", "Supplier", "Status"]
        print(tabulate(penerimaan, headers=headers, tablefmt="fancy_grid"))
        
        id_penerimaan = int(input("\nMasukkan ID Penerimaan yang akan diretur: "))
        
        mycursor.execute("""
            SELECT pb.id_penerimaan, s.nama_supplier, s.id_supplier
            FROM penerimaan_barang pb
            JOIN order_supplier os ON pb.order_id = os.id_order
            JOIN supplier s ON os.supplier_id = s.id_supplier
            WHERE pb.id_penerimaan = %s
        """, (id_penerimaan,))
        penerimaan_data = mycursor.fetchone()
        
        if not penerimaan_data:
            print("Penerimaan tidak ditemukan!")
            return
        
        nama_supplier = penerimaan_data[1]
        id_supplier = penerimaan_data[2]
        
        mycursor.execute("""
            SELECT p.nama_produk, dp.quantity_diterima, dp.harga_beli_satuan,
                   dp.tanggal_kadaluarsa, dp.nomor_batch
            FROM detail_penerimaan dp
            JOIN produk p ON dp.produk_id = p.id_produk
            WHERE dp.penerimaan_id = %s
        """, (id_penerimaan,))
        detail_penerimaan = mycursor.fetchall()
        
        if not detail_penerimaan:
            print("Detail penerimaan tidak ditemukan!")
            return
        
        headers = ["Nama Item", "Quantity Diterima", "Harga Beli", "Kadaluarsa", "Batch"]
        print(f"\nDetail Penerimaan dari {nama_supplier}:")
        print(tabulate(detail_penerimaan, headers=headers, tablefmt="fancy_grid"))
        
        jumlah_item_retur = int(input("\nJumlah jenis item yang diretur ke supplier: "))
        alasan = kekosongan('Alasan retur ke supplier')
        
        mycursor.execute("""
            INSERT INTO retur_supplier (tanggal_retur, alasan, status_retur, 
                                      penerimaan_id, admin_id, supplier_id)
            VALUES (CURRENT_DATE, %s, 'Menunggu', %s, %s, %s)
            RETURNING id_retur_supplier
        """, (alasan, id_penerimaan, pk_user_recent, id_supplier))
        id_retur_supplier = mycursor.fetchone()[0]
        
        print("\n=== DETAIL ITEM YANG DIRETUR KE SUPPLIER ===")
        for i in range(jumlah_item_retur):
            print(f"\nItem {i+1}:")
            id_produk = int(input("ID Produk: "))
            quantity = int(input("Jumlah yang diretur: "))
            alasan_detail = input("Alasan retur untuk item ini: ")
            
            mycursor.execute("""
                SELECT dp.quantity_diterima FROM detail_penerimaan dp
                WHERE dp.penerimaan_id = %s AND dp.produk_id = %s
            """, (id_penerimaan, id_produk))
            result = mycursor.fetchone()
            
            if not result:
                print(f"Produk ID {id_produk} tidak ditemukan dalam penerimaan ini!")
                continue
                
            if quantity > result[0]:
                print(f"Jumlah retur tidak boleh lebih dari yang diterima ({result[0]})!")
                continue
            
            mycursor.execute("""
                INSERT INTO detail_retur_supplier (retur_supplier_id, produk_id, quantity, alasan_detail)
                VALUES (%s, %s, %s, %s)
            """, (id_retur_supplier, id_produk, quantity, alasan_detail))
            
            mycursor.execute("UPDATE produk SET stok = stok - %s WHERE id_produk = %s", (quantity, id_produk))
        
        conn.commit()
        print(f"\nRetur ke supplier berhasil dibuat! ID Retur Supplier: {id_retur_supplier}")
        
    except Exception as e:
        conn.rollback()
        print(f"Gagal membuat retur ke supplier: {e}")

def lihat_retur_ke_supplier():
    print("\n=== RIWAYAT RETUR KE SUPPLIER ===")
    try:
        mycursor.execute("""
            SELECT rs.id_retur_supplier, rs.tanggal_retur, rs.alasan, rs.status_retur,
                   s.nama_supplier, a.nama_admin, pb.nomor_surat_jalan
            FROM retur_supplier rs
            JOIN supplier s ON rs.supplier_id = s.id_supplier
            JOIN admin a ON rs.admin_id = a.id_admin
            JOIN penerimaan_barang pb ON rs.penerimaan_id = pb.id_penerimaan
            ORDER BY rs.tanggal_retur DESC
        """)
        retur_list = mycursor.fetchall()
        
        if retur_list:
            headers = ["ID Retur", "Tanggal", "Alasan", "Status", "Supplier", "Admin", "No Surat Jalan"]
            print(tabulate(retur_list, headers=headers, tablefmt="fancy_grid"))
        else:
            print("Belum ada data retur ke supplier")
    except Exception as e:
        print(f"Error: {e}")
        conn.rollback()

# ==================== FUNGSI MENU SUPPLIER ====================
def lihat_order_dari_apotek():
    print("\n=== ORDER DARI APOTEK ===")
    try:
        conn.rollback()
        
        mycursor.execute("""
            SELECT os.id_order, os.tanggal_order, os.total_order, os.total_pembayaran,
                   a.nama_admin, os.status_order, os.catatan
            FROM order_supplier os
            JOIN admin a ON os.admin_id = a.id_admin
            WHERE os.supplier_id = %s
            ORDER BY os.tanggal_order DESC
        """, (pk_user_recent,))
        orders = mycursor.fetchall()
        
        if orders:
            headers = ["ID Order", "Tanggal", "Total Order", "Total Bayar", "Admin", "Status", "Catatan"]
            print(tabulate(orders, headers=headers, tablefmt="fancy_grid"))
        else:
            print("Belum ada order dari apotek")
    except Exception as e:
        print(f"Error: {e}")
        conn.rollback()

def konfirmasi_order_supplier():
    print("\n=== KONFIRMASI ORDER DARI APOTEK ===")
    try:
        conn.rollback()
        
        mycursor.execute("""
            SELECT os.id_order, os.tanggal_order, os.total_order, os.status_order,
                   a.nama_admin, os.catatan
            FROM order_supplier os
            JOIN admin a ON os.admin_id = a.id_admin
            WHERE os.supplier_id = %s AND os.status_order = 'Menunggu'
            ORDER BY os.tanggal_order
        """, (pk_user_recent,))
        orders = mycursor.fetchall()
        
        if not orders:
            print("Tidak ada order yang menunggu konfirmasi")
            return
        
        headers = ["ID Order", "Tanggal", "Total Order", "Status", "Admin", "Catatan"]
        print(tabulate(orders, headers=headers, tablefmt="fancy_grid"))
        
        id_order = int(input("\nMasukkan ID Order untuk dikonfirmasi: "))
        
        print("\nPilih tindakan:")
        print("1. Terima dan Proses Order")
        print("2. Tolak Order")
        print("3. Lihat Detail Order")
        print("0. Batal")
        
        pilihan = input("Pilihan: ")
        
        if pilihan == '1':
            mycursor.execute("UPDATE order_supplier SET status_order = 'Diproses' WHERE id_order = %s", (id_order,))
            conn.commit()
            print("Order berhasil dikonfirmasi dan sedang diproses!")
            
        elif pilihan == '2':
            alasan_penolakan = input("Alasan penolakan order: ")
            mycursor.execute("UPDATE order_supplier SET status_order = 'Batal', catatan = %s WHERE id_order = %s", 
                           (f"Ditolak supplier: {alasan_penolakan}", id_order))
            conn.commit()
            print("Order berhasil ditolak!")
            
        elif pilihan == '3':
            mycursor.execute("""
                SELECT p.nama_produk, det_ord.quantity, det_ord.harga_satuan, det_ord.subtotal
                FROM detail_order det_ord
                JOIN produk p ON det_ord.produk_id = p.id_produk
                WHERE det_ord.order_id = %s
            """, (id_order,))
            detail = mycursor.fetchall()
            
            if detail:
                headers = ["Nama Item", "Quantity", "Harga Satuan", "Subtotal"]
                print("\nDetail Order:")
                print(tabulate(detail, headers=headers, tablefmt="fancy_grid"))
            else:
                print("Detail order tidak ditemukan")
                
    except Exception as e:
        conn.rollback()
        print(f"Error: {e}")

def ubah_status_order():
    print("\n=== UBAH STATUS ORDER ===")
    
    try:
        conn.rollback()
        
        mycursor.execute("""
            SELECT os.id_order, os.tanggal_order, os.total_order, os.status_order
            FROM order_supplier os
            WHERE os.supplier_id = %s AND os.status_order = 'Diproses'
            ORDER BY os.tanggal_order
        """, (pk_user_recent,))
        orders = mycursor.fetchall()
        
        if not orders:
            print("Tidak ada order yang sedang diproses!")
            return
        
        headers = ["ID Order", "Tanggal", "Total", "Status"]
        print("Order yang sedang diproses:")
        print(tabulate(orders, headers=headers, tablefmt="fancy_grid"))
        
        id_order = int(input("\nMasukkan ID Order yang akan dikirim: "))
        
        mycursor.execute("""
            SELECT status_order 
            FROM order_supplier 
            WHERE id_order = %s AND supplier_id = %s
        """, (id_order, pk_user_recent))
        
        result = mycursor.fetchone()
        if not result:
            print("Order tidak ditemukan atau bukan milik Anda!")
            return
        
        if result[0] != 'Diproses':
            print(f"Order tidak bisa dikirim karena statusnya '{result[0]}'")
            print("Hanya order dengan status 'Diproses' yang bisa diubah menjadi 'Dikirim'")
            return
        
        nomor_resi = input("Nomor Resi/Pengiriman (opsional): ")
        catatan = input("Catatan pengiriman (opsional): ")
        
        print(f"\nOrder ID: {id_order}")
        print("Status akan diubah dari 'Diproses' menjadi 'Dikirim'")
        konfirmasi = input("Konfirmasi perubahan status? (y/n): ").lower()
        
        if konfirmasi == 'y':
            update_catatan = f"Status diubah oleh supplier. Resi: {nomor_resi}" if nomor_resi else "Status diubah oleh supplier"
            if catatan:
                update_catatan += f" | {catatan}"
                
            mycursor.execute("""
                UPDATE order_supplier 
                SET status_order = 'Dikirim', catatan = CONCAT(COALESCE(catatan, ''), ' | ', %s)
                WHERE id_order = %s
            """, (update_catatan, id_order))
            
            conn.commit()
            print("Status order berhasil diubah menjadi 'Dikirim'!")
        else:
            print("Perubahan status dibatalkan.")
            
    except Exception as e:
        conn.rollback()
        print(f"Error: {e}")

def lihat_riwayat_order_supplier():
    print("\n=== RIWAYAT ORDER ===")
    try:
        conn.rollback()
        
        mycursor.execute("""
            SELECT os.id_order, os.tanggal_order, os.total_order, os.status_order
            FROM order_supplier os
            WHERE os.supplier_id = %s
            ORDER BY os.tanggal_order DESC
        """, (pk_user_recent,))
        orders = mycursor.fetchall()
        
        if orders:
            headers = ["ID Order", "Tanggal", "Total Order", "Status"]
            print(tabulate(orders, headers=headers, tablefmt="fancy_grid"))
        else:
            print("Belum ada riwayat order")
    except Exception as e:
        print(f"Error: {e}")
        conn.rollback()

def konfirmasi_retur_dari_apotek():
    print("\n=== KONFIRMASI RETUR DARI APOTEK ===")
    try:
        conn.rollback()
        
        mycursor.execute("""
            SELECT rs.id_retur_supplier, rs.tanggal_retur, rs.alasan, rs.status_retur,
                   pb.nomor_surat_jalan, a.nama_admin
            FROM retur_supplier rs
            JOIN penerimaan_barang pb ON rs.penerimaan_id = pb.id_penerimaan
            JOIN admin a ON rs.admin_id = a.id_admin
            WHERE rs.supplier_id = %s AND rs.status_retur = 'Menunggu'
            ORDER BY rs.tanggal_retur
        """, (pk_user_recent,))
        retur_list = mycursor.fetchall()
        
        if not retur_list:
            print("Tidak ada retur yang menunggu konfirmasi")
            return
        
        headers = ["ID Retur", "Tanggal", "Alasan", "Status", "No Surat Jalan", "Admin"]
        print(tabulate(retur_list, headers=headers, tablefmt="fancy_grid"))
        
        id_retur = int(input("\nMasukkan ID Retur untuk dikonfirmasi: "))
        
        mycursor.execute("""
            SELECT p.nama_produk, drs.quantity, drs.alasan_detail
            FROM detail_retur_supplier drs
            JOIN produk p ON drs.produk_id = p.id_produk
            WHERE drs.retur_supplier_id = %s
        """, (id_retur,))
        detail_retur = mycursor.fetchall()
        
        if detail_retur:
            headers = ["Nama Item", "Quantity Diretur", "Alasan Detail"]
            print("\nDetail Retur:")
            print(tabulate(detail_retur, headers=headers, tablefmt="fancy_grid"))
        
        print("\nPilih tindakan:")
        print("1. Terima Retur")
        print("2. Tolak Retur")
        print("0. Batal")
        
        pilihan = input("Pilihan: ")
        
        if pilihan == '1':
            catatan = input("Catatan konfirmasi (opsional): ")
            mycursor.execute("UPDATE retur_supplier SET status_retur = 'Dikonfirmasi' WHERE id_retur_supplier = %s", (id_retur,))
            conn.commit()
            print("Retur berhasil dikonfirmasi!")
            
        elif pilihan == '2':
            alasan_penolakan = input("Alasan penolakan retur: ")
            mycursor.execute("UPDATE retur_supplier SET status_retur = 'Ditolak' WHERE id_retur_supplier = %s", (id_retur,))
            
            mycursor.execute("""
                SELECT drs.produk_id, drs.quantity
                FROM detail_retur_supplier drs
                WHERE drs.retur_supplier_id = %s
            """, (id_retur,))
            items = mycursor.fetchall()
            
            for item in items:
                produk_id, quantity = item
                mycursor.execute("UPDATE produk SET stok = stok + %s WHERE id_produk = %s", (quantity, produk_id))
            
            conn.commit()
            print("Retur ditolak dan stok telah dikembalikan!")
                
    except Exception as e:
        conn.rollback()
        print(f"Error: {e}")

def lihat_detail_order_supplier():
    print("\n=== DETAIL ORDER ===")
    
    try:
        conn.rollback()
        
        mycursor.execute("""
            SELECT os.id_order, os.tanggal_order, os.status_order, os.total_order
            FROM order_supplier os
            WHERE os.supplier_id = %s
            ORDER BY os.tanggal_order DESC
        """, (pk_user_recent,))
        orders = mycursor.fetchall()
        
        if not orders:
            print("Anda belum memiliki order!")
            return
        
        headers = ["ID Order", "Tanggal", "Status", "Total"]
        print("Daftar Order Anda:")
        print(tabulate(orders, headers=headers, tablefmt="fancy_grid"))
        
        id_order = int(input("\nMasukkan ID Order untuk melihat detail: "))
        
        mycursor.execute("""
            SELECT COUNT(*) 
            FROM order_supplier 
            WHERE id_order = %s AND supplier_id = %s
        """, (id_order, pk_user_recent))
        
        if mycursor.fetchone()[0] == 0:
            print("Order tidak ditemukan atau bukan milik Anda!")
            return
        
        mycursor.execute("""
            SELECT p.nama_produk, det_ord.quantity, det_ord.harga_satuan, det_ord.subtotal, p.jenis_produk
            FROM detail_order det_ord
            JOIN produk p ON det_ord.produk_id = p.id_produk
            WHERE det_ord.order_id = %s
        """, (id_order,))
        detail = mycursor.fetchall()
        
        if detail:
            headers = ["Nama Item", "Quantity", "Harga Satuan", "Subtotal", "Jenis"]
            print("\n=== DETAIL ORDER ===")
            print(tabulate(detail, headers=headers, tablefmt="fancy_grid"))
            
            mycursor.execute("""
                SELECT os.tanggal_order, os.total_order, os.status_order, 
                       os.total_pembayaran, a.nama_admin, os.catatan
                FROM order_supplier os
                JOIN admin a ON os.admin_id = a.id_admin
                WHERE os.id_order = %s
            """, (id_order,))
            order_info = mycursor.fetchone()
            
            if order_info:
                print("\n=== INFO ORDER ===")
                print(f"Tanggal Order: {order_info[0]}")
                print(f"Total Order: Rp{order_info[1]:,.2f}")
                print(f"Total Pembayaran: Rp{order_info[3]:,.2f}")
                print(f"Status: {order_info[2]}")
                print(f"Admin Pemesan: {order_info[4]}")
                if order_info[5]:
                    print(f"Catatan: {order_info[5]}")
        else:
            print("Detail order tidak ditemukan!")
            
    except ValueError:
        print("ID Order harus berupa angka!")
    except Exception as e:
        print(f"Error: {e}")
        conn.rollback()

# ==================== MENU FUNCTIONS ====================
def kelola_obat():
    while True:
        management_obat()
        pilihan = input("Pilih menu (0-7): ")
        
        if pilihan == '1':
            lihat_semua_obat()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '2':
            tambah_obat()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '3':
            edit_obat()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '4':
            hapus_obat()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '5':
            cari_obat()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '6':
            lihat_detail_obat()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '7':
            perbarui_detail_obat()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '0':
            break
        else:
            print("Pilihan tidak valid!")

def kelola_barang_non_obat():
    while True:
        management_non_obat()
        pilihan = input("Pilih menu (0-6): ")
        
        if pilihan == '1':
            lihat_semua_barang_non_obat()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '2':
            tambah_barang_non_obat()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '3':
            edit_barang_non_obat()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '4':
            hapus_barang_non_obat()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '5':
            cari_barang_non_obat()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '6':
            lihat_detail_barang_non_obat()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '0':
            break
        else:
            print("Pilihan tidak valid!")

def kelola_pembelian_supplier():
    while True:
        pembelian_supplier()
        pilihan = input("Pilih menu (0-4): ")
        
        if pilihan == '1':
            buat_order_baru()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '2':
            lihat_riwayat_order()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '3':
            cari_order()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '4':
            detail_order()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '0':
            break
        else:
            print("Pilihan tidak valid!")

def kelola_penerimaan_barang():
    while True:
        penerimaan_barang()
        pilihan = input("Pilih menu (0-3): ")
        
        if pilihan == '1':
            terima_barang_supplier()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '2':
            lihat_riwayat_penerimaan()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '3':
            cari_penerimaan()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '0':
            break
        else:
            print("Pilihan tidak valid!")

def kelola_laporan():
    while True:
        laporan_sistem()
        pilihan = input("Pilih menu (0-6): ")
        
        if pilihan == '1':
            laporan_penjualan()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '2':
            laporan_pembelian_supplier()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '3':
            laporan_stok_obat()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '4':
            laporan_stok_barang_non_obat()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '5':
            laporan_penerimaan()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '6':
            lihat_retur_ke_supplier()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '0':
            break
        else:
            print("Pilihan tidak valid!")

def halaman_admin():
    while True:
        menu_admin()
        pilihan = input("Pilih menu (0-7): ")
        
        if pilihan == '1':
            kelola_obat()
        elif pilihan == '2':
            kelola_barang_non_obat()
        elif pilihan == '3':
            buat_retur_ke_supplier()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '4':
            lihat_supplier()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '5':
            kelola_pembelian_supplier()
        elif pilihan == '6':
            kelola_penerimaan_barang()
        elif pilihan == '7':
            kelola_laporan()
        elif pilihan == '0':
            break
        else:
            print("Pilihan tidak valid!")

def halaman_kasir():
    while True:
        menu_kasir()
        pilihan = input("Pilih menu (0-4): ")
        
        if pilihan == '1':
            buat_transaksi()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '2':
            lihat_stok_obat()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '3':
            lihat_stok_barang_non_obat()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '4':
            lihat_riwayat_transaksi()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '0':
            break
        else:
            print("Pilihan tidak valid!")

def halaman_supplier():
    while True:
        menu_supplier()
        pilihan = input("Pilih menu (0-6): ")
        
        if pilihan == '1':
            lihat_order_dari_apotek()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '2':
            konfirmasi_order_supplier()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '3':
            ubah_status_order()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '4':
            lihat_riwayat_order_supplier()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '5':
            konfirmasi_retur_dari_apotek()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '6':
            lihat_detail_order_supplier()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '0':
            break
        else:
            print("Pilihan tidak valid!")

# ==================== FUNGSI PENDAFTARAN ====================
def daftar_supplier():
    print("\n=== PENDAFTARAN SUPPLIER BARU ===")
    
    nama_supplier = kekosongan('Nama Supplier')
    
    username = ''
    username = kekosongan('Username')
    mycursor.execute("SELECT EXISTS (SELECT 1 FROM supplier WHERE username ILIKE %s)", (username,))
    cek_username = mycursor.fetchone()[0]
    while cek_username:
        print("Username telah digunakan!")
        username = kekosongan('Username')
        mycursor.execute("SELECT EXISTS (SELECT 1 FROM supplier WHERE username ILIKE %s)", (username,))
        cek_username = mycursor.fetchone()[0]
        if not cek_username:
            print("Username bisa digunakan!")
            break
    
    password = kekosongan('Password')
    kontak = kekosongan('Kontak (No. HP/Telepon)')
    jenis_supplier = kekosongan('Jenis Supplier (Farmasi/Alat Kesehatan/dll)')
    
    print("\n==========================================================")
    print("DATA ALAMAT SUPPLIER")
    print("==========================================================")
    print("Silakan isi alamat lengkap supplier:\n")
    
    print("--- ALAMAT DETAIL ---")
    jalan = kekosongan('Jalan/Nomor/Gang')
    
    print("\n--- DATA WILAYAH ---")
    nama_kecamatan = kekosongan('Kecamatan')
    nama_kabupaten = kekosongan('Kabupaten/Kota')
    nama_provinsi = kekosongan('Provinsi')
    
    print("\n----------------------------------------------------------")
    print("RINGKASAN ALAMAT:")
    print("----------------------------------------------------------")
    print(f"Jalan     : {jalan}")
    print(f"Kecamatan : {nama_kecamatan}")
    print(f"Kabupaten : {nama_kabupaten}")
    print(f"Provinsi  : {nama_provinsi}")
    print("----------------------------------------------------------")
    
    konfirmasi = input("\nApakah data alamat sudah benar? (y/n): ").lower()
    if konfirmasi != 'y':
        print("Pendaftaran dibatalkan. Silakan ulangi.")
        return
    
    try:
        mycursor.execute("SELECT id_provinsi FROM provinsi WHERE nama_provinsi ILIKE %s", (nama_provinsi,))
        provinsi_result = mycursor.fetchone()
        
        if provinsi_result:
            id_provinsi = provinsi_result[0]
            print(f"Provinsi '{nama_provinsi}' ditemukan")
        else:
            mycursor.execute("INSERT INTO provinsi (nama_provinsi) VALUES (%s) RETURNING id_provinsi", (nama_provinsi,))
            id_provinsi = mycursor.fetchone()[0]
            print(f"Provinsi '{nama_provinsi}' berhasil ditambahkan")
        
        mycursor.execute("""
            SELECT id_kabupaten FROM kabupaten 
            WHERE nama_kabupaten ILIKE %s AND provinsi_id = %s
        """, (nama_kabupaten, id_provinsi))
        kabupaten_result = mycursor.fetchone()
        
        if kabupaten_result:
            id_kabupaten = kabupaten_result[0]
            print(f"Kabupaten '{nama_kabupaten}' ditemukan")
        else:
            mycursor.execute("""
                INSERT INTO kabupaten (nama_kabupaten, provinsi_id) 
                VALUES (%s, %s) RETURNING id_kabupaten
            """, (nama_kabupaten, id_provinsi))
            id_kabupaten = mycursor.fetchone()[0]
            print(f"Kabupaten '{nama_kabupaten}' berhasil ditambahkan")
        
        mycursor.execute("""
            SELECT id_kecamatan FROM kecamatan 
            WHERE nama_kecamatan ILIKE %s AND kabupaten_id = %s
        """, (nama_kecamatan, id_kabupaten))
        kecamatan_result = mycursor.fetchone()
        
        if kecamatan_result:
            id_kecamatan = kecamatan_result[0]
            print(f"Kecamatan '{nama_kecamatan}' ditemukan")
        else:
            mycursor.execute("""
                INSERT INTO kecamatan (nama_kecamatan, kabupaten_id) 
                VALUES (%s, %s) RETURNING id_kecamatan
            """, (nama_kecamatan, id_kabupaten))
            id_kecamatan = mycursor.fetchone()[0]
            print(f"Kecamatan '{nama_kecamatan}' berhasil ditambahkan")
        
        mycursor.execute("""
            INSERT INTO alamat (jalan, kecamatan_id) 
            VALUES (%s, %s) RETURNING id_alamat
        """, (jalan, id_kecamatan))
        id_alamat = mycursor.fetchone()[0]
        print("Data alamat berhasil disimpan")
        
        mycursor.execute("""
            INSERT INTO supplier (nama_supplier, kontak, jenis_supplier, 
                                 username, password, alamat_id, status_aktif)
            VALUES (%s, %s, %s, %s, %s, %s, 'Y')
        """, (nama_supplier, kontak, jenis_supplier, username, password, id_alamat))
        
        conn.commit()
        
        print("\n==========================================================")
        print("PENDAFTARAN SUPPLIER BERHASIL!")
        print("==========================================================")
        print(f"Nama Supplier : {nama_supplier}")
        print(f"Username      : {username}")
        print(f"Kontak        : {kontak}")
        print(f"Jenis         : {jenis_supplier}")
        print(f"Alamat        : {jalan}")
        print(f"Wilayah       : {nama_kecamatan}, {nama_kabupaten}, {nama_provinsi}")
        print("==========================================================")
        input("\nTekan Enter untuk melanjutkan...")
        
    except Exception as e:
        conn.rollback()
        print(f"\nGagal mendaftarkan supplier: {e}")
        input("Tekan Enter untuk melanjutkan...")

def daftar_admin():
    print("\n=== PENDAFTARAN ADMIN BARU ===")
    
    nama_admin = kekosongan('Nama Admin')
    
    username = ''
    username = kekosongan('Username')
    mycursor.execute("SELECT EXISTS (SELECT 1 FROM admin WHERE username ILIKE %s)", (username,))
    cek_username = mycursor.fetchone()[0]
    while cek_username:
        print("Username telah digunakan!")
        username = kekosongan('Username')
        mycursor.execute("SELECT EXISTS (SELECT 1 FROM admin WHERE username ILIKE %s)", (username,))
        cek_username = mycursor.fetchone()[0]
        if not cek_username:
            print("Username bisa digunakan!")
            break
    
    password = kekosongan('Password')
    
    try:
        mycursor.execute("""
            INSERT INTO admin (nama_admin, username, password, status_aktif)
            VALUES (%s, %s, %s, 'Y')
        """, (nama_admin, username, password))
        conn.commit()
        print("\nPendaftaran admin berhasil!")
        input("Tekan enter untuk melanjutkan...")
    except Exception as e:
        conn.rollback()
        print(f"Gagal mendaftar: {e}")
        input("Tekan enter untuk melanjutkan...")

def daftar_kasir():
    print("\n=== PENDAFTARAN KASIR BARU ===")
    
    nama_kasir = kekosongan('Nama Kasir')
    
    username = ''
    username = kekosongan('Username')
    mycursor.execute("SELECT EXISTS (SELECT 1 FROM kasir WHERE username ILIKE %s)", (username,))
    cek_username = mycursor.fetchone()[0]
    while cek_username:
        print("Username telah digunakan!")
        username = kekosongan('Username')
        mycursor.execute("SELECT EXISTS (SELECT 1 FROM kasir WHERE username ILIKE %s)", (username,))
        cek_username = mycursor.fetchone()[0]
        if not cek_username:
            print("Username bisa digunakan!")
            break
    
    password = kekosongan('Password')
    
    try:
        mycursor.execute("""
            INSERT INTO kasir (nama_kasir, username, password, status_aktif)
            VALUES (%s, %s, %s, 'Y')
        """, (nama_kasir, username, password))
        conn.commit()
        print("\nPendaftaran kasir berhasil!")
        input("Tekan enter untuk melanjutkan...")
    except Exception as e:
        conn.rollback()
        print(f"Gagal mendaftar: {e}")
        input("Tekan enter untuk melanjutkan...")

# ==================== FUNGSI MENU ====================
def login_menu():
    print("""
    +==========================================================+
    ||========================================================||
    ||          Selamat Datang di Sistem Informasi            ||
    ||               Manajemen Apotek Sederhana               ||
    ||========================================================||
    ||                                                        ||
    ||                  1. Login Admin                        ||
    ||                  2. Login Kasir                        ||
    ||                  3. Login Supplier                     ||      
    ||                  4. Daftar Akun Baru                   ||
    ||                  5. Keluar                             ||
    ||                                                        ||
    ||========================================================||
    +==========================================================+
    """)

def daftar_menu():
    print("""
    +==========================================================+
    ||==================== DAFTAR AKUN BARU ==================||
    ||                                                        ||
    ||                  1. Daftar sebagai Admin               ||
    ||                  2. Daftar sebagai Kasir               ||
    ||                  3. Daftar sebagai Supplier            ||
    ||                  0. Kembali                            ||
    ||                                                        ||
    ||========================================================||
    +==========================================================+
    """)

def menu_admin():
    print("""
+==========================================================+
||======================= MENU ADMIN =====================||
||                                                        ||
||               1. Manajemen Obat                        ||
||               2. Manajemen Barang Non Obat             ||
||               3. Retur ke Supplier                     ||
||               4. Lihat Supplier                        ||
||               5. Pembelian ke Supplier                 ||
||               6. Penerimaan Barang                     ||
||               7. Laporan Sistem                        ||
||               0. Logout                                ||
||                                                        ||
+==========================================================+
""")

def management_obat():
    print("""
    +==========================================================+
    ||========================================================||
    ||                    MANAJEMEN OBAT                      ||
    ||========================================================||
    ||                                                        ||
    ||                1. Lihat Semua Obat                     ||
    ||                2. Tambah Obat                          ||
    ||                3. Edit Obat                            ||
    ||                4. Hapus Obat                           ||
    ||                5. Cari Obat                            ||
    ||                6. Lihat Detail Obat                    ||
    ||                7. Perbarui Detail Obat                 ||
    ||                0. Kembali                              ||
    ||                                                        ||
    ||========================================================||
    +==========================================================+
    """)

def management_non_obat():
    print("""
    +==========================================================+
    ||========================================================||
    ||              MANAJEMEN BARANG NON OBAT                 ||
    ||========================================================||
    ||                                                        ||
    ||            1. Lihat Semua Barang Non Obat              ||
    ||            2. Tambah Barang Non Obat                   ||
    ||            3. Edit Barang Non Obat                     ||
    ||            4. Hapus Barang Non Obat                    ||
    ||            5. Cari Barang Non Obat                     ||
    ||            6. Lihat Detail Barang Non Obat             ||
    ||            0. Kembali                                  ||
    ||                                                        ||
    ||========================================================||
    +==========================================================+
    """)

def pembelian_supplier():
    print("""
    +==========================================================+
    ||========================================================||
    ||            PEMBELIAN BARANG KE SUPPLIER                ||
    ||========================================================||
    ||                                                        ||
    ||                1. Buat Order Baru                      ||
    ||                2. Lihat Riwayat Order                  ||
    ||                3. Cari Order                           ||
    ||                4. Detail Order                         ||
    ||                0. Kembali                              ||
    ||                                                        ||
    ||========================================================||
    +==========================================================+
    """)

def penerimaan_barang():
    print("""
    +==========================================================+
    ||========================================================||
    ||                   PENERIMAAN BARANG                    ||
    ||========================================================||
    ||                                                        ||
    ||                1. Terima Barang dari Supplier          ||
    ||                2. Lihat Riwayat Penerimaan             ||
    ||                3. Cari Penerimaan                      ||
    ||                0. Kembali                              ||
    ||                                                        ||
    ||========================================================||
    +==========================================================+
    """)

def laporan_sistem():
    print("""
    +==========================================================+
    ||========================================================||
    ||                        LAPORAN                         ||
    ||========================================================||
    ||                                                        ||
    ||                1. Laporan Penjualan                    ||
    ||                2. Laporan Pembelian dari Supplier      ||
    ||                3. Laporan Stok Obat                    ||
    ||                4. Laporan Stok Barang Non Obat         ||
    ||                5. Laporan Penerimaan                   ||
    ||                6. Retur ke Supplier                    ||
    ||                0. Kembali                              ||
    ||                                                        ||
    ||========================================================||
    +==========================================================+
    """)

def menu_kasir():
    print("""
    +==========================================================+
    ||======================= MENU KASIR =====================||
    ||                                                        ||
    ||               1. Transaksi Penjualan                   ||
    ||               2. Lihat Stok Obat                       ||
    ||               3. Lihat Stok Barang Non Obat            ||
    ||               4. Riwayat Transaksi                     ||
    ||               0. Logout                                ||
    ||                                                        ||
    ||========================================================||
    +==========================================================+
    """)

def menu_supplier():
    print("""
    +==========================================================+
    ||===================== MENU SUPPLIER ====================||
    ||                                                        ||
    ||               1. Lihat Order dari Apotek               ||
    ||               2. Konfirmasi Order Baru                 ||
    ||               3. Ubah Status Order ke 'Dikirim'        ||
    ||               4. Lihat Riwayat Order                   ||
    ||               5. Konfirmasi Retur dari Apotek          ||
    ||               6. Lihat Detail Order                    ||
    ||               0. Logout                                ||
    ||                                                        ||
    ||========================================================||
    +==========================================================+
    """)

def menu_daftar_akun():
    while True:
        daftar_menu()
        pilihan = input("Pilih menu (0-3): ")
        
        if pilihan == '1':
            daftar_admin()
        elif pilihan == '2':
            daftar_kasir()
        elif pilihan == '3':
            daftar_supplier()
        elif pilihan == '0':
            break
        else:
            print("Pilihan tidak valid!")

# ==================== FUNGSI LOGIN ====================
def login_function(role):
    global pk_user_recent, user_recent, nama_user, role_user
    
    username = input("username: ")
    
    if role == 'admin':
        mycursor.execute("SELECT password, id_admin, nama_admin FROM admin WHERE username ILIKE %s AND status_aktif = 'Y'", (username,))
    elif role == 'kasir':
        mycursor.execute("SELECT password, id_kasir, nama_kasir FROM kasir WHERE username ILIKE %s AND status_aktif = 'Y'", (username,))
    elif role == 'supplier':
        mycursor.execute("SELECT password, id_supplier, nama_supplier FROM supplier WHERE username ILIKE %s AND status_aktif = 'Y'", (username,))
    
    result = mycursor.fetchone()
    
    if not result:
        print("Username tidak terdaftar atau akun tidak aktif!")
        return False
    
    cek_password = result[0]
    
    password = input("password: ")
    
    attempts = 1
    max_attempts = 3
    
    while password != cek_password:
        print(f"PASSWORD SALAH! Percobaan {attempts}/{max_attempts}")
        
        if attempts >= max_attempts:
            print("Terlalu banyak percobaan gagal. Kembali ke menu utama.")
            return False
        
        attempts += 1
        password = input("password: ")
        
        if password == cek_password:
            print("password benar!")
            break
    
    user_recent = username
    role_user = role
    pk_user_recent = result[1]
    nama_user = result[2]
    
    print('LOGIN BERHASIL!')
    input("Tekan enter untuk melanjutkan...")
    return True

def login():
    while True:
        login_menu()
        pilihan = input("Pilih menu (1-5): ")
        
        if pilihan == '1':
            if login_function('admin'):
                halaman_admin()
        elif pilihan == '2':
            if login_function('kasir'):
                halaman_kasir()
        elif pilihan == '3':
            if login_function('supplier'):
                halaman_supplier()
        elif pilihan == '4':
            menu_daftar_akun()
        elif pilihan == '5':
            print("Terima kasih telah menggunakan sistem apotek!")
            break
        else:
            print("Pilihan tidak valid!")

def main():
    print("=== SISTEM MANAJEMEN APOTEK ===")
    login()
    mycursor.close()
    conn.close()

if __name__ == "__main__":
    main()