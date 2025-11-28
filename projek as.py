import psycopg2 as pg
from tabulate import tabulate
from datetime import datetime

# Koneksi Database
conn = pg.connect(
    host="localhost",
    database="projekan",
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

def kekosongan(x, y):
    x = input(f'{y}: ')
    while len(x.strip()) == 0:
        print(f"{y} tidak boleh kosong atau spasi")
        x = input(f'{y}: ')
        if not len(x.strip()) == 0:
            break
    return x

# ==================== FUNGSI-FUNGSI UTILITY ====================
def lihat_stok_obat():
    print("\n=== LIHAT STOK OBAT ===")
    try:
        mycursor.execute("""
            SELECT o.id_obat, o.nama_obat, k.jenis_obat, o.harga, o.stok
            FROM obat o
            JOIN kategori k ON o.id_kategori = k.id_kategori
            WHERE o.stok > 0
            ORDER BY o.nama_obat
        """)
        obat = mycursor.fetchall()
        
        if obat:
            headers = ["ID", "Nama Obat", "Kategori", "Harga", "Stok"]
            print(tabulate(obat, headers=headers, tablefmt="fancy_grid"))
        else:
            print("Tidak ada obat dalam stok")
    except Exception as e:
        print(f"Error: {e}")

def lihat_semua_obat():
    print("\n=== SEMUA DATA OBAT ===")
    try:
        mycursor.execute("""
            SELECT o.id_obat, o.nama_obat, k.jenis_obat, o.harga, o.stok, 
                   d.tanggal_kadaluarsa
            FROM obat o
            JOIN kategori k ON o.id_kategori = k.id_kategori
            LEFT JOIN detail_obat d ON o.id_obat = d.id_obat
            ORDER BY o.nama_obat
        """)
        obat = mycursor.fetchall()
        
        if obat:
            headers = ["ID", "Nama Obat", "Kategori", "Harga", "Stok", "Kadaluarsa"]
            print(tabulate(obat, headers=headers, tablefmt="fancy_grid"))
        else:
            print("Tidak ada data obat")
    except Exception as e:
        print(f"Error: {e}")

def cari_obat():
    print("\n=== CARI OBAT ===")
    keyword = input("Masukkan nama obat atau kategori: ")
    
    try:
        mycursor.execute(f"""
            SELECT o.id_obat, o.nama_obat, k.jenis_obat, o.harga, o.stok, 
                   d.tanggal_kadaluarsa
            FROM obat o
            JOIN kategori k ON o.id_kategori = k.id_kategori
            LEFT JOIN detail_obat d ON o.id_obat = d.id_obat
            WHERE o.nama_obat ILIKE '%{keyword}%' OR k.jenis_obat ILIKE '%{keyword}%'
            ORDER BY o.nama_obat
        """)
        obat = mycursor.fetchall()
        
        if obat:
            headers = ["ID", "Nama Obat", "Kategori", "Harga", "Stok", "Kadaluarsa"]
            print(tabulate(obat, headers=headers, tablefmt="fancy_grid"))
        else:
            print(f"Tidak ditemukan obat dengan kata kunci '{keyword}'")
    except Exception as e:
        print(f"Error: {e}")

def lihat_detail_obat():
    print("\n=== LIHAT DETAIL OBAT ===")
    try:
        id_obat = int(input("Masukkan ID Obat: "))
        
        mycursor.execute(f"""
            SELECT o.id_obat, o.nama_obat, k.jenis_obat, o.harga, o.stok,
                   d.komposisi, d.dosis, d.tanggal_kadaluarsa, 
                   d.aturan_konsumsi, d.efek_penggunaan
            FROM obat o
            JOIN kategori k ON o.id_kategori = k.id_kategori
            LEFT JOIN detail_obat d ON o.id_obat = d.id_obat
            WHERE o.id_obat = {id_obat}
        """)
        detail = mycursor.fetchone()
        
        if detail:
            print(f"\n=== DETAIL LENGKAP OBAT ===")
            print(f"ID Obat: {detail[0]}")
            print(f"Nama: {detail[1]}")
            print(f"Kategori: {detail[2]}")
            print(f"Harga: Rp{detail[3]:,.2f}")
            print(f"Stok: {detail[4]}")
            print(f"Komposisi: {detail[5] or 'Tidak tercantum'}")
            print(f"Dosis: {detail[6] or 'Tidak tercantum'}")
            print(f"Tanggal Kadaluarsa: {detail[7] or 'Tidak tercantum'}")
            print(f"Aturan Konsumsi: {detail[8] or 'Tidak tercantum'}")
            print(f"Efek Penggunaan: {detail[9] or 'Tidak tercantum'}")
        else:
            print("Obat tidak ditemukan!")
            
    except ValueError:
        print("ID harus berupa angka!")

def lihat_riwayat_transaksi():
    print("\n=== RIWAYAT TRANSAKSI ===")
    try:
        mycursor.execute("""
            SELECT t.id_transaksi, t.total_harga, t.status_transaksi,
                   k.nama_kasir, t.id_transaksi
            FROM transaksi t
            JOIN kasir k ON t.id_kasir = k.id_kasir
            ORDER BY t.id_transaksi DESC
            LIMIT 10
        """)
        transaksi = mycursor.fetchall()
        
        if transaksi:
            headers = ["ID Transaksi", "Total Harga", "Status", "Kasir"]
            print(tabulate(transaksi, headers=headers, tablefmt="fancy_grid"))
        else:
            print("Belum ada transaksi")
    except Exception as e:
        print(f"Error: {e}")

def lihat_supplier():
    print("\n=== DAFTAR SUPPLIER ===")
    try:
        mycursor.execute("""
            SELECT s.id_supplier, s.nama_supplier, s.jenis_supplier, s.kontak
            FROM supplier s
            ORDER BY s.nama_supplier
        """)
        supplier = mycursor.fetchall()
        
        if supplier:
            headers = ["ID", "Nama Supplier", "Jenis", "Kontak"]
            print(tabulate(supplier, headers=headers, tablefmt="fancy_grid"))
        else:
            print("Tidak ada data supplier")
    except Exception as e:
        print(f"Error: {e}")

# ==================== FUNGSI BARANG NON OBAT ====================
def lihat_semua_barang_non_obat():
    print("\n=== SEMUA DATA BARANG NON OBAT ===")
    try:
        mycursor.execute("""
            SELECT b.id_barang_non_obat, b.nama_barang, b.harga, b.stok, 
                   d.merk
            FROM barang_non_obat b
            LEFT JOIN detail_barang_non_obat d ON b.id_barang_non_obat = d.id_barang_non_obat
            ORDER BY b.nama_barang
        """)
        barang = mycursor.fetchall()
        
        if barang:
            headers = ["ID", "Nama Barang", "Harga", "Stok", "Merk"]
            print(tabulate(barang, headers=headers, tablefmt="fancy_grid"))
        else:
            print("Tidak ada data barang non obat")
    except Exception as e:
        print(f"Error: {e}")

def lihat_stok_barang_non_obat():
    print("\n=== LIHAT STOK BARANG NON OBAT ===")
    try:
        mycursor.execute("""
            SELECT b.id_barang_non_obat, b.nama_barang, b.harga, b.stok, 
                   d.merk
            FROM barang_non_obat b
            LEFT JOIN detail_barang_non_obat d ON b.id_barang_non_obat = d.id_barang_non_obat
            WHERE b.stok > 0
            ORDER BY b.nama_barang
        """)
        barang = mycursor.fetchall()
        
        if barang:
            headers = ["ID", "Nama Barang", "Harga", "Stok", "Merk"]
            print(tabulate(barang, headers=headers, tablefmt="fancy_grid"))
        else:
            print("Tidak ada barang non obat dalam stok")
    except Exception as e:
        print(f"Error: {e}")

def cari_barang_non_obat():
    print("\n=== CARI BARANG NON OBAT ===")
    keyword = input("Masukkan nama barang atau merk: ")
    
    try:
        mycursor.execute(f"""
            SELECT b.id_barang_non_obat, b.nama_barang, b.harga, b.stok, 
                   d.merk
            FROM barang_non_obat b
            LEFT JOIN detail_barang_non_obat d ON b.id_barang_non_obat = d.id_barang_non_obat
            WHERE b.nama_barang ILIKE '%{keyword}%' OR d.merk ILIKE '%{keyword}%'
            ORDER BY b.nama_barang
        """)
        barang = mycursor.fetchall()
        
        if barang:
            headers = ["ID", "Nama Barang", "Harga", "Stok", "Merk"]
            print(tabulate(barang, headers=headers, tablefmt="fancy_grid"))
        else:
            print(f"Tidak ditemukan barang dengan kata kunci '{keyword}'")
    except Exception as e:
        print(f"Error: {e}")

def tambah_barang_non_obat():
    print("\n=== TAMBAH BARANG NON OBAT BARU ===")
    
    try:
        nama_barang = kekosongan('', 'Nama Barang')
        harga = float(kekosongan('', 'Harga'))
        stok = int(kekosongan('', 'Stok'))
        
        # Input data detail barang
        print("\n=== DATA DETAIL BARANG ===")
        merk = input("Merk (kosongkan jika tidak ada): ")
        
        # Insert barang non obat
        mycursor.execute(f"""
            INSERT INTO barang_non_obat (nama_barang, harga, stok)
            VALUES ('{nama_barang}', {harga}, {stok})
            RETURNING id_barang_non_obat
        """)
        id_barang_baru = mycursor.fetchone()[0]
        
        # Insert detail barang jika merk diisi
        if merk.strip():
            mycursor.execute(f"""
                INSERT INTO detail_barang_non_obat (merk, id_barang_non_obat)
                VALUES ('{merk}', {id_barang_baru})
            """)
        
        conn.commit()
        print("Barang non obat berhasil ditambahkan!")
        
    except Exception as e:
        conn.rollback()
        print(f"Gagal menambah barang: {e}")

def edit_barang_non_obat():
    print("\n=== EDIT BARANG NON OBAT ===")
    lihat_semua_barang_non_obat()
    
    try:
        id_barang = int(input("\nMasukkan ID Barang yang akan diedit: "))
        
        # Cek apakah barang exists
        mycursor.execute(f"SELECT EXISTS(SELECT 1 FROM barang_non_obat WHERE id_barang_non_obat = {id_barang})")
        if not mycursor.fetchone()[0]:
            print("Barang tidak ditemukan!")
            return
        
        print("\n=== EDIT DATA DASAR BARANG ===")
        print("Kosongkan field jika tidak ingin mengubah")
        nama_baru = input("Nama Barang Baru: ")
        harga_baru = input("Harga Baru: ")
        stok_baru = input("Stok Baru: ")
        
        update_query = "UPDATE barang_non_obat SET "
        updates = []
        
        if nama_baru.strip():
            updates.append(f"nama_barang = '{nama_baru}'")
        if harga_baru.strip():
            updates.append(f"harga = {float(harga_baru)}")
        if stok_baru.strip():
            updates.append(f"stok = {int(stok_baru)}")
            
        if updates:
            update_query += ", ".join(updates) + f" WHERE id_barang_non_obat = {id_barang}"
            mycursor.execute(update_query)
        
        # Edit data detail barang
        print("\n=== EDIT DATA DETAIL BARANG ===")
        print("Kosongkan field jika tidak ingin mengubah")
        merk_baru = input("Merk Baru: ")
        
        # Cek apakah sudah ada detail_barang_non_obat
        mycursor.execute(f"SELECT id_detail_barang_non_obat FROM detail_barang_non_obat WHERE id_barang_non_obat = {id_barang}")
        existing_detail = mycursor.fetchone()
        
        if existing_detail:
            # Update detail yang sudah ada
            if merk_baru.strip():
                mycursor.execute(f"UPDATE detail_barang_non_obat SET merk = '{merk_baru}' WHERE id_barang_non_obat = {id_barang}")
        else:
            # Buat detail baru jika belum ada dan merk diisi
            if merk_baru.strip():
                mycursor.execute(f"""
                    INSERT INTO detail_barang_non_obat (merk, id_barang_non_obat)
                    VALUES ('{merk_baru}', {id_barang})
                """)
        
        conn.commit()
        print("Data barang non obat berhasil diupdate!")
            
    except Exception as e:
        conn.rollback()
        print(f"Gagal mengedit barang: {e}")

def lihat_detail_barang_non_obat():
    print("\n=== LIHAT DETAIL BARANG NON OBAT ===")
    try:
        id_barang = int(input("Masukkan ID Barang: "))
        
        mycursor.execute(f"""
            SELECT b.id_barang_non_obat, b.nama_barang, b.harga, b.stok,
                   d.merk
            FROM barang_non_obat b
            LEFT JOIN detail_barang_non_obat d ON b.id_barang_non_obat = d.id_barang_non_obat
            WHERE b.id_barang_non_obat = {id_barang}
        """)
        detail = mycursor.fetchone()
        
        if detail:
            print(f"\n=== DETAIL BARANG NON OBAT ===")
            print(f"ID Barang: {detail[0]}")
            print(f"Nama: {detail[1]}")
            print(f"Harga: Rp{detail[2]:,.2f}")
            print(f"Stok: {detail[3]}")
            print(f"Merk: {detail[4] or 'Tidak tercantum'}")
        else:
            print("Barang tidak ditemukan!")
            
    except ValueError:
        print("ID harus berupa angka!")

# ==================== FUNGSI RETUR BARANG (LENGKAP) ====================
def buat_retur_baru():
    print("\n=== BUAT RETUR BARU ===")
    
    try:
        # Tampilkan transaksi terbaru
        mycursor.execute("""
            SELECT t.id_transaksi, t.total_harga, t.status_transaksi, k.nama_kasir
            FROM transaksi t
            JOIN kasir k ON t.id_kasir = k.id_kasir
            ORDER BY t.id_transaksi DESC
            LIMIT 5
        """)
        transaksi = mycursor.fetchall()
        
        if not transaksi:
            print("Belum ada transaksi untuk diretur!")
            return
        
        headers = ["ID Transaksi", "Total Harga", "Status", "Kasir"]
        print(tabulate(transaksi, headers=headers, tablefmt="fancy_grid"))
        
        id_transaksi = int(input("\nMasukkan ID Transaksi yang akan diretur: "))
        
        # Cek apakah transaksi exists
        mycursor.execute(f"SELECT EXISTS(SELECT 1 FROM transaksi WHERE id_transaksi = {id_transaksi})")
        if not mycursor.fetchone()[0]:
            print("Transaksi tidak ditemukan!")
            return
        
        # Tampilkan detail transaksi
        mycursor.execute(f"""
            SELECT 
                CASE 
                    WHEN dt.id_obat IS NOT NULL THEN o.nama_obat
                    WHEN dt.id_barang_non_obat IS NOT NULL THEN b.nama_barang
                END as nama_item,
                dt.quantity,
                CASE 
                    WHEN dt.id_obat IS NOT NULL THEN o.harga
                    WHEN dt.id_barang_non_obat IS NOT NULL THEN b.harga
                END as harga_satuan,
                dt.quantity * 
                CASE 
                    WHEN dt.id_obat IS NOT NULL THEN o.harga
                    WHEN dt.id_barang_non_obat IS NOT NULL THEN b.harga
                END as total_harga
            FROM detail_transaksi dt
            LEFT JOIN obat o ON dt.id_obat = o.id_obat
            LEFT JOIN barang_non_obat b ON dt.id_barang_non_obat = b.id_barang_non_obat
            WHERE dt.id_transaksi = {id_transaksi}
        """)
        detail_transaksi = mycursor.fetchall()
        
        if not detail_transaksi:
            print("Detail transaksi tidak ditemukan!")
            return
        
        headers = ["Nama Item", "Quantity", "Harga Satuan", "Total Harga"]
        print("\nDetail Transaksi:")
        print(tabulate(detail_transaksi, headers=headers, tablefmt="fancy_grid"))
        
        # Input data retur
        jumlah_retur = int(input("\nJumlah item yang diretur: "))
        alasan = input("Alasan retur: ")
        
        # Insert data retur
        mycursor.execute(f"""
            INSERT INTO retur (jumlah_retur, alasan, tanggal_retur, status_retur, id_transaksi)
            VALUES ({jumlah_retur}, '{alasan}', CURRENT_DATE, 'Menunggu Konfirmasi', {id_transaksi})
            RETURNING id_retur
        """)
        id_retur = mycursor.fetchone()[0]
        
        # Input detail retur
        print("\n=== DETAIL ITEM YANG DIRETUR ===")
        for i in range(jumlah_retur):
            print(f"\nItem {i+1}:")
            jenis_item = input("Jenis item (1. Obat / 2. Barang Non Obat): ")
            
            if jenis_item == '1':
                lihat_stok_obat()
                id_obat = int(input("ID Obat: "))
                alasan_retur = input("Alasan retur untuk item ini: ")
                
                mycursor.execute(f"""
                    INSERT INTO detail_retur (id_retur, id_obat, alasan_retur)
                    VALUES ({id_retur}, {id_obat}, '{alasan_retur}')
                """)
                
                # Update stok obat (kembalikan stok)
                mycursor.execute(f"""
                    UPDATE obat SET stok = stok + 1 
                    WHERE id_obat = {id_obat}
                """)
                
            elif jenis_item == '2':
                lihat_stok_barang_non_obat()
                id_barang = int(input("ID Barang: "))
                alasan_retur = input("Alasan retur untuk item ini: ")
                
                mycursor.execute(f"""
                    INSERT INTO detail_retur (id_retur, id_barang_non_obat, alasan_retur)
                    VALUES ({id_retur}, {id_barang}, '{alasan_retur}')
                """)
                
                # Update stok barang
                mycursor.execute(f"""
                    UPDATE barang_non_obat SET stok = stok + 1 
                    WHERE id_barang_non_obat = {id_barang}
                """)
        
        conn.commit()
        print(f"\nRetur berhasil dibuat! ID Retur: {id_retur}")
        
    except Exception as e:
        conn.rollback()
        print(f"Gagal membuat retur: {e}")

def lihat_riwayat_retur():
    print("\n=== RIWAYAT RETUR ===")
    try:
        mycursor.execute("""
            SELECT r.id_retur, r.jumlah_retur, r.alasan, r.tanggal_retur, 
                   r.status_retur, t.id_transaksi
            FROM retur r
            JOIN transaksi t ON r.id_transaksi = t.id_transaksi
            ORDER BY r.tanggal_retur DESC
        """)
        retur = mycursor.fetchall()
        
        if retur:
            headers = ["ID Retur", "Jumlah", "Alasan", "Tanggal", "Status", "ID Transaksi"]
            print(tabulate(retur, headers=headers, tablefmt="fancy_grid"))
        else:
            print("Belum ada data retur")
    except Exception as e:
        print(f"Error: {e}")

def cari_retur():
    print("\n=== CARI RETUR ===")
    keyword = input("Masukkan ID Retur atau ID Transaksi: ")
    
    try:
        mycursor.execute(f"""
            SELECT r.id_retur, r.jumlah_retur, r.alasan, r.tanggal_retur, 
                   r.status_retur, t.id_transaksi
            FROM retur r
            JOIN transaksi t ON r.id_transaksi = t.id_transaksi
            WHERE r.id_retur::TEXT LIKE '%{keyword}%' OR t.id_transaksi::TEXT LIKE '%{keyword}%'
            ORDER BY r.tanggal_retur DESC
        """)
        retur = mycursor.fetchall()
        
        if retur:
            headers = ["ID Retur", "Jumlah", "Alasan", "Tanggal", "Status", "ID Transaksi"]
            print(tabulate(retur, headers=headers, tablefmt="fancy_grid"))
        else:
            print(f"Tidak ditemukan retur dengan kata kunci '{keyword}'")
    except Exception as e:
        print(f"Error: {e}")

def kelola_retur():
    while True:
        retur_barang()
        pilihan = input("Pilih menu (0-3): ")
        
        if pilihan == '1':
            buat_retur_baru()
        elif pilihan == '2':
            lihat_riwayat_retur()
        elif pilihan == '3':
            cari_retur()
        elif pilihan == '0':
            break
        else:
            print("Pilihan tidak valid!")

# ==================== FUNGSI PEMBELIAN SUPPLIER (LENGKAP) ====================
def buat_order_baru():
    print("\n=== BUAT ORDER BARU ===")
    
    try:
        # Tampilkan supplier
        lihat_supplier()
        id_supplier = int(input("\nPilih ID Supplier: "))
        
        # Cek apakah supplier exists
        mycursor.execute(f"SELECT EXISTS(SELECT 1 FROM supplier WHERE id_supplier = {id_supplier})")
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
                id_obat = int(input("\nID Obat: "))
                quantity = int(input("Jumlah: "))
                harga_beli = float(input("Harga Beli per item: "))
                
                # Cek apakah obat exists
                mycursor.execute(f"SELECT nama_obat FROM obat WHERE id_obat = {id_obat}")
                result = mycursor.fetchone()
                
                if not result:
                    print("Obat tidak ditemukan!")
                    continue
                
                nama_obat = result[0]
                items.append(('obat', id_obat, quantity, harga_beli, nama_obat))
                total_order += harga_beli * quantity
                print(f"Ditambahkan: {nama_obat} x{quantity} = Rp{harga_beli * quantity:,}")
                
            elif pilihan == '2':
                lihat_semua_barang_non_obat()
                id_barang = int(input("\nID Barang: "))
                quantity = int(input("Jumlah: "))
                harga_beli = float(input("Harga Beli per item: "))
                
                # Cek apakah barang exists
                mycursor.execute(f"SELECT nama_barang FROM barang_non_obat WHERE id_barang_non_obat = {id_barang}")
                result = mycursor.fetchone()
                
                if not result:
                    print("Barang tidak ditemukan!")
                    continue
                
                nama_barang = result[0]
                items.append(('barang', id_barang, quantity, harga_beli, nama_barang))
                total_order += harga_beli * quantity
                print(f"Ditambahkan: {nama_barang} x{quantity} = Rp{harga_beli * quantity:,}")
        
        if not items:
            print("Tidak ada item dalam order!")
            return
        
        print(f"\nTOTAL ORDER: Rp{total_order:,.2f}")
        total_pembayaran = float(input("Total Pembayaran: Rp"))
        
        konfirmasi = input("\nKonfirmasi order? (y/n): ").lower()
        
        if konfirmasi == 'y':
            # Insert order
            mycursor.execute(f"""
                INSERT INTO order_supplier (tanggal_order, total_order, total_pembayaran, id_supplier, id_admin)
                VALUES (CURRENT_DATE, {total_order}, {total_pembayaran}, {id_supplier}, {pk_user_recent})
                RETURNING id_order
            """)
            id_order = mycursor.fetchone()[0]
            
            # Insert detail order
            for item in items:
                item_type, item_id, quantity, harga_beli, nama = item
                
                if item_type == 'obat':
                    mycursor.execute(f"""
                        INSERT INTO detail_order (id_order, id_obat, quantity)
                        VALUES ({id_order}, {item_id}, {quantity})
                    """)
                else:
                    mycursor.execute(f"""
                        INSERT INTO detail_order (id_order, id_barang_non_obat, quantity)
                        VALUES ({id_order}, {item_id}, {quantity})
                    """)
            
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
                   s.nama_supplier, a.nama_admin
            FROM order_supplier os
            JOIN supplier s ON os.id_supplier = s.id_supplier
            JOIN admin a ON os.id_admin = a.id_admin
            ORDER BY os.tanggal_order DESC
        """)
        orders = mycursor.fetchall()
        
        if orders:
            headers = ["ID Order", "Tanggal", "Total Order", "Total Bayar", "Supplier", "Admin"]
            print(tabulate(orders, headers=headers, tablefmt="fancy_grid"))
        else:
            print("Belum ada data order")
    except Exception as e:
        print(f"Error: {e}")

def cari_order():
    print("\n=== CARI ORDER ===")
    keyword = input("Masukkan ID Order atau Nama Supplier: ")
    
    try:
        mycursor.execute(f"""
            SELECT os.id_order, os.tanggal_order, os.total_order, os.total_pembayaran,
                   s.nama_supplier, a.nama_admin
            FROM order_supplier os
            JOIN supplier s ON os.id_supplier = s.id_supplier
            JOIN admin a ON os.id_admin = a.id_admin
            WHERE os.id_order::TEXT LIKE '%{keyword}%' OR s.nama_supplier ILIKE '%{keyword}%'
            ORDER BY os.tanggal_order DESC
        """)
        orders = mycursor.fetchall()
        
        if orders:
            headers = ["ID Order", "Tanggal", "Total Order", "Total Bayar", "Supplier", "Admin"]
            print(tabulate(orders, headers=headers, tablefmt="fancy_grid"))
        else:
            print(f"Tidak ditemukan order dengan kata kunci '{keyword}'")
    except Exception as e:
        print(f"Error: {e}")

def kelola_pembelian_supplier():
    while True:
        pembelian_supplier()
        pilihan = input("Pilih menu (0-3): ")
        
        if pilihan == '1':
            buat_order_baru()
        elif pilihan == '2':
            lihat_riwayat_order()
        elif pilihan == '3':
            cari_order()
        elif pilihan == '0':
            break
        else:
            print("Pilihan tidak valid!")

# ==================== FUNGSI PENERIMAAN BARANG (LENGKAP) ====================
def terima_barang_supplier():
    print("\n=== TERIMA BARANG DARI SUPPLIER ===")
    
    try:
        # Tampilkan order yang belum diterima
        mycursor.execute("""
            SELECT os.id_order, os.tanggal_order, s.nama_supplier, os.total_order
            FROM order_supplier os
            JOIN supplier s ON os.id_supplier = s.id_supplier
            WHERE NOT EXISTS (
                SELECT 1 FROM penerimaan_barang pb WHERE pb.id_order = os.id_order
            )
            ORDER BY os.tanggal_order
        """)
        orders = mycursor.fetchall()
        
        if not orders:
            print("Tidak ada order yang menunggu penerimaan!")
            return
        
        headers = ["ID Order", "Tanggal Order", "Supplier", "Total Order"]
        print(tabulate(orders, headers=headers, tablefmt="fancy_grid"))
        
        id_order = int(input("\nMasukkan ID Order: "))
        
        # Cek apakah order exists
        mycursor.execute(f"SELECT EXISTS(SELECT 1 FROM order_supplier WHERE id_order = {id_order})")
        if not mycursor.fetchone()[0]:
            print("Order tidak ditemukan!")
            return
        
        # Tampilkan detail order
        mycursor.execute(f"""
            SELECT 
                CASE 
                    WHEN do.id_obat IS NOT NULL THEN o.nama_obat
                    WHEN do.id_barang_non_obat IS NOT NULL THEN b.nama_barang
                END as nama_item,
                do.quantity
            FROM detail_order do
            LEFT JOIN obat o ON do.id_obat = o.id_obat
            LEFT JOIN barang_non_obat b ON do.id_barang_non_obat = b.id_barang_non_obat
            WHERE do.id_order = {id_order}
        """)
        detail_order = mycursor.fetchall()
        
        headers = ["Nama Item", "Quantity Dipesan"]
        print("\nDetail Order:")
        print(tabulate(detail_order, headers=headers, tablefmt="fancy_grid"))
        
        # Input data penerimaan
        nomor_surat_jalan = input("\nNomor Surat Jalan: ")
        
        # Insert penerimaan barang
        mycursor.execute(f"""
            INSERT INTO penerimaan_barang (tanggal_terima, nomor_surat_jalan, status_penerimaan, id_order, id_admin)
            VALUES (CURRENT_DATE, '{nomor_surat_jalan}', 'Diterima', {id_order}, {pk_user_recent})
            RETURNING id_penerimaan
        """)
        id_penerimaan = mycursor.fetchone()[0]
        
        # Input detail penerimaan
        print("\n=== DETAIL PENERIMAAN BARANG ===")
        for item in detail_order:
            nama_item, quantity_dipesan = item
            print(f"\nItem: {nama_item}")
            quantity_diterima = int(input("Quantity yang diterima: "))
            harga_beli_satuan = float(input("Harga beli satuan: "))
            tanggal_kadaluarsa = input("Tanggal kadaluarsa (YYYY-MM-DD, kosongkan jika tidak ada): ")
            
            # Cari ID item berdasarkan nama
            if "obat" in nama_item.lower():
                mycursor.execute(f"SELECT id_obat FROM obat WHERE nama_obat = '{nama_item}'")
                result = mycursor.fetchone()
                if result:
                    id_obat = result[0]
                    
                    mycursor.execute(f"""
                        INSERT INTO detail_penerimaan (quantity_diterima, harga_beli_satuan, tanggal_kadaluarsa, id_penerimaan, id_obat)
                        VALUES ({quantity_diterima}, {harga_beli_satuan}, %s, {id_penerimaan}, {id_obat})
                    """, (tanggal_kadaluarsa if tanggal_kadaluarsa.strip() else None,))
                    
                    # Update stok obat
                    mycursor.execute(f"""
                        UPDATE obat SET stok = stok + {quantity_diterima} 
                        WHERE id_obat = {id_obat}
                    """)
            else:
                mycursor.execute(f"SELECT id_barang_non_obat FROM barang_non_obat WHERE nama_barang = '{nama_item}'")
                result = mycursor.fetchone()
                if result:
                    id_barang = result[0]
                    
                    mycursor.execute(f"""
                        INSERT INTO detail_penerimaan (quantity_diterima, harga_beli_satuan, tanggal_kadaluarsa, id_penerimaan, id_barang_non_obat)
                        VALUES ({quantity_diterima}, {harga_beli_satuan}, %s, {id_penerimaan}, {id_barang})
                    """, (tanggal_kadaluarsa if tanggal_kadaluarsa.strip() else None,))
                    
                    # Update stok barang
                    mycursor.execute(f"""
                        UPDATE barang_non_obat SET stok = stok + {quantity_diterima} 
                        WHERE id_barang_non_obat = {id_barang}
                    """)
        
        conn.commit()
        print(f"\nPenerimaan barang berhasil! ID Penerimaan: {id_penerimaan}")
        
    except Exception as e:
        conn.rollback()
        print(f"Gagal menerima barang: {e}")

def lihat_riwayat_penerimaan():
    print("\n=== RIWAYAT PENERIMAAN ===")
    try:
        mycursor.execute("""
            SELECT pb.id_penerimaan, pb.tanggal_terima, pb.nomor_surat_jalan, pb.status_penerimaan,
                   s.nama_supplier, a.nama_admin
            FROM penerimaan_barang pb
            JOIN order_supplier os ON pb.id_order = os.id_order
            JOIN supplier s ON os.id_supplier = s.id_supplier
            JOIN admin a ON pb.id_admin = a.id_admin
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

def cari_penerimaan():
    print("\n=== CARI PENERIMAAN ===")
    keyword = input("Masukkan ID Penerimaan atau No Surat Jalan: ")
    
    try:
        mycursor.execute(f"""
            SELECT pb.id_penerimaan, pb.tanggal_terima, pb.nomor_surat_jalan, pb.status_penerimaan,
                   s.nama_supplier, a.nama_admin
            FROM penerimaan_barang pb
            JOIN order_supplier os ON pb.id_order = os.id_order
            JOIN supplier s ON os.id_supplier = s.id_supplier
            JOIN admin a ON pb.id_admin = a.id_admin
            WHERE pb.id_penerimaan::TEXT LIKE '%{keyword}%' OR pb.nomor_surat_jalan ILIKE '%{keyword}%'
            ORDER BY pb.tanggal_terima DESC
        """)
        penerimaan = mycursor.fetchall()
        
        if penerimaan:
            headers = ["ID Penerimaan", "Tanggal", "No Surat Jalan", "Status", "Supplier", "Admin"]
            print(tabulate(penerimaan, headers=headers, tablefmt="fancy_grid"))
        else:
            print(f"Tidak ditemukan penerimaan dengan kata kunci '{keyword}'")
    except Exception as e:
        print(f"Error: {e}")

def kelola_penerimaan_barang():
    while True:
        penerimaan_barang()
        pilihan = input("Pilih menu (0-3): ")
        
        if pilihan == '1':
            terima_barang_supplier()
        elif pilihan == '2':
            lihat_riwayat_penerimaan()
        elif pilihan == '3':
            cari_penerimaan()
        elif pilihan == '0':
            break
        else:
            print("Pilihan tidak valid!")

# ==================== FUNGSI LAPORAN SISTEM (LENGKAP) ====================
def laporan_penjualan():
    print("\n=== LAPORAN PENJUALAN ===")
    try:
        # Total penjualan
        mycursor.execute("""
            SELECT 
                COUNT(*) as total_transaksi,
                SUM(total_harga) as total_penjualan,
                AVG(total_harga) as rata_rata_transaksi,
                MAX(total_harga) as transaksi_terbesar,
                MIN(total_harga) as transaksi_terkecil
            FROM transaksi 
            WHERE status_transaksi = 'Selesai'
        """)
        laporan = mycursor.fetchone()
        
        if laporan[0]:
            print("=== RINGKASAN PENJUALAN ===")
            print(f"Total Transaksi: {laporan[0]}")
            print(f"Total Penjualan: Rp{laporan[1]:,.2f}")
            print(f"Rata-rata Transaksi: Rp{laporan[2]:,.2f}")
            print(f"Transaksi Terbesar: Rp{laporan[3]:,.2f}")
            print(f"Transaksi Terkecil: Rp{laporan[4]:,.2f}")
            
            # Penjualan per hari
            print("\n=== PENJUALAN 7 HARI TERAKHIR ===")
            mycursor.execute("""
                SELECT DATE(tanggal_order), COUNT(*), SUM(total_harga)
                FROM (
                    SELECT DATE(tanggal_order) as tanggal_order, total_harga
                    FROM order_supplier 
                    WHERE tanggal_order >= CURRENT_DATE - INTERVAL '7 days'
                    UNION ALL
                    SELECT DATE(tanggal_retur) as tanggal_order, -total_harga as total_harga
                    FROM retur r
                    JOIN transaksi t ON r.id_transaksi = t.id_transaksi
                    WHERE tanggal_retur >= CURRENT_DATE - INTERVAL '7 days'
                ) sales
                GROUP BY DATE(tanggal_order)
                ORDER BY DATE(tanggal_order) DESC
            """)
            penjualan_harian = mycursor.fetchall()
            
            if penjualan_harian:
                headers = ["Tanggal", "Jumlah Transaksi", "Total Penjualan"]
                print(tabulate(penjualan_harian, headers=headers, tablefmt="fancy_grid"))
        else:
            print("Belum ada data penjualan")
    except Exception as e:
        print(f"Error: {e}")

def laporan_retur():
    print("\n=== LAPORAN RETUR ===")
    try:
        mycursor.execute("""
            SELECT 
                COUNT(*) as total_retur,
                SUM(jumlah_retur) as total_item_retur,
                AVG(jumlah_retur) as rata_rata_item_retur
            FROM retur
        """)
        laporan = mycursor.fetchone()
        
        if laporan[0]:
            print("=== RINGKASAN RETUR ===")
            print(f"Total Retur: {laporan[0]}")
            print(f"Total Item Diretur: {laporan[1]}")
            print(f"Rata-rata Item per Retur: {laporan[2]:.1f}")
            
            # Retur berdasarkan status
            print("\n=== RETUR BERDASARKAN STATUS ===")
            mycursor.execute("""
                SELECT status_retur, COUNT(*), SUM(jumlah_retur)
                FROM retur
                GROUP BY status_retur
            """)
            retur_status = mycursor.fetchall()
            
            if retur_status:
                headers = ["Status", "Jumlah Retur", "Total Item"]
                print(tabulate(retur_status, headers=headers, tablefmt="fancy_grid"))
            
            # Top 5 alasan retur
            print("\n=== TOP 5 ALASAN RETUR ===")
            mycursor.execute("""
                SELECT alasan, COUNT(*) as jumlah
                FROM retur
                WHERE alasan IS NOT NULL AND alasan != ''
                GROUP BY alasan
                ORDER BY jumlah DESC
                LIMIT 5
            """)
            top_alasan = mycursor.fetchall()
            
            if top_alasan:
                headers = ["Alasan", "Jumlah"]
                print(tabulate(top_alasan, headers=headers, tablefmt="fancy_grid"))
        else:
            print("Belum ada data retur")
    except Exception as e:
        print(f"Error: {e}")

def laporan_pembelian_supplier():
    print("\n=== LAPORAN PEMBELIAN DARI SUPPLIER ===")
    try:
        mycursor.execute("""
            SELECT 
                COUNT(*) as total_pembelian,
                SUM(total_order) as total_nilai_pembelian,
                AVG(total_order) as rata_rata_pembelian,
                MIN(total_order) as pembelian_terkecil,
                MAX(total_order) as pembelian_terbesar
            FROM order_supplier
        """)
        laporan = mycursor.fetchone()
        
        if laporan[0]:
            print("=== RINGKASAN PEMBELIAN ===")
            print(f"Total Pembelian: {laporan[0]}")
            print(f"Total Nilai Pembelian: Rp{laporan[1]:,.2f}")
            print(f"Rata-rata Pembelian: Rp{laporan[2]:,.2f}")
            print(f"Pembelian Terkecil: Rp{laporan[3]:,.2f}")
            print(f"Pembelian Terbesar: Rp{laporan[4]:,.2f}")
            
            # Pembelian per supplier
            print("\n=== PEMBELIAN PER SUPPLIER ===")
            mycursor.execute("""
                SELECT s.nama_supplier, COUNT(*) as jumlah_order, SUM(os.total_order) as total_pembelian
                FROM order_supplier os
                JOIN supplier s ON os.id_supplier = s.id_supplier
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

def laporan_stok_obat():
    print("\n=== LAPORAN STOK OBAT ===")
    try:
        mycursor.execute("""
            SELECT 
                COUNT(*) as total_obat,
                SUM(stok) as total_stok,
                SUM(harga * stok) as nilai_stok,
                AVG(stok) as rata_rata_stok
            FROM obat
        """)
        laporan = mycursor.fetchone()
        
        if laporan[0]:
            print("=== RINGKASAN STOK OBAT ===")
            print(f"Total Jenis Obat: {laporan[0]}")
            print(f"Total Stok Obat: {laporan[1]}")
            print(f"Nilai Total Stok: Rp{laporan[2]:,.2f}")
            print(f"Rata-rata Stok per Obat: {laporan[3]:.1f}")
            
            # Obat dengan stok rendah
            print("\n=== OBAT DENGAN STOK RENDAH (<10) ===")
            mycursor.execute("""
                SELECT nama_obat, stok, harga, (stok * harga) as nilai_stok
                FROM obat 
                WHERE stok < 10 
                ORDER BY stok ASC
            """)
            stok_rendah = mycursor.fetchall()
            if stok_rendah:
                headers = ["Nama Obat", "Stok", "Harga", "Nilai Stok"]
                print(tabulate(stok_rendah, headers=headers, tablefmt="fancy_grid"))
            else:
                print("Tidak ada obat dengan stok rendah")
            
            # Obat dengan stok tertinggi
            print("\n=== 5 OBAT DENGAN STOK TERTINGGI ===")
            mycursor.execute("""
                SELECT nama_obat, stok, harga, (stok * harga) as nilai_stok
                FROM obat 
                ORDER BY stok DESC 
                LIMIT 5
            """)
            stok_tinggi = mycursor.fetchall()
            if stok_tinggi:
                headers = ["Nama Obat", "Stok", "Harga", "Nilai Stok"]
                print(tabulate(stok_tinggi, headers=headers, tablefmt="fancy_grid"))
        else:
            print("Tidak ada data obat")
    except Exception as e:
        print(f"Error: {e}")

def laporan_stok_barang_non_obat():
    print("\n=== LAPORAN STOK BARANG NON OBAT ===")
    try:
        mycursor.execute("""
            SELECT 
                COUNT(*) as total_barang,
                SUM(stok) as total_stok,
                SUM(harga * stok) as nilai_stok,
                AVG(stok) as rata_rata_stok
            FROM barang_non_obat
        """)
        laporan = mycursor.fetchone()
        
        if laporan[0]:
            print("=== RINGKASAN STOK BARANG NON OBAT ===")
            print(f"Total Jenis Barang: {laporan[0]}")
            print(f"Total Stok Barang: {laporan[1]}")
            print(f"Nilai Total Stok: Rp{laporan[2]:,.2f}")
            print(f"Rata-rata Stok per Barang: {laporan[3]:.1f}")
            
            # Barang dengan stok rendah
            print("\n=== BARANG DENGAN STOK RENDAH (<5) ===")
            mycursor.execute("""
                SELECT nama_barang, stok, harga, (stok * harga) as nilai_stok
                FROM barang_non_obat 
                WHERE stok < 5 
                ORDER BY stok ASC
            """)
            stok_rendah = mycursor.fetchall()
            if stok_rendah:
                headers = ["Nama Barang", "Stok", "Harga", "Nilai Stok"]
                print(tabulate(stok_rendah, headers=headers, tablefmt="fancy_grid"))
            else:
                print("Tidak ada barang dengan stok rendah")
        else:
            print("Tidak ada data barang non obat")
    except Exception as e:
        print(f"Error: {e}")

def kelola_laporan():
    while True:
        laporan_sistem()
        pilihan = input("Pilih menu (0-5): ")
        
        if pilihan == '1':
            laporan_penjualan()
        elif pilihan == '2':
            laporan_retur()
        elif pilihan == '3':
            laporan_pembelian_supplier()
        elif pilihan == '4':
            laporan_stok_obat()
        elif pilihan == '5':
            laporan_stok_barang_non_obat()
        elif pilihan == '0':
            break
        else:
            print("Pilihan tidak valid!")

# ==================== FUNGSI MANAJEMEN OBAT ====================
def tambah_obat():
    print("\n=== TAMBAH OBAT BARU ===")
    
    try:
        nama_obat = kekosongan('', 'Nama Obat')
        harga = float(kekosongan('', 'Harga'))
        stok = int(kekosongan('', 'Stok'))
        
        # Tampilkan kategori yang tersedia
        mycursor.execute("SELECT id_kategori, jenis_obat FROM kategori")
        kategori = mycursor.fetchall()
        print("\nKategori yang tersedia:")
        for kat in kategori:
            print(f"{kat[0]}. {kat[1]}")
        
        id_kategori = int(input("\nPilih ID Kategori: "))
        
        # Input data detail obat
        print("\n=== DATA DETAIL OBAT ===")
        komposisi = input("Komposisi (kosongkan jika tidak ada): ")
        dosis = input("Dosis (kosongkan jika tidak ada): ")
        tanggal_kadaluarsa = input("Tanggal Kadaluarsa (YYYY-MM-DD): ")
        aturan_konsumsi = input("Aturan Konsumsi (kosongkan jika tidak ada): ")
        efek_penggunaan = input("Efek Penggunaan (kosongkan jika tidak ada): ")
        
        # Insert obat
        mycursor.execute(f"""
            INSERT INTO obat (nama_obat, harga, stok, id_kategori)
            VALUES ('{nama_obat}', {harga}, {stok}, {id_kategori})
            RETURNING id_obat
        """)
        id_obat_baru = mycursor.fetchone()[0]
        
        # Insert detail obat
        mycursor.execute(f"""
            INSERT INTO detail_obat (komposisi, dosis, tanggal_kadaluarsa, 
                                   aturan_konsumsi, efek_penggunaan, id_obat, id_admin)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (komposisi, dosis, tanggal_kadaluarsa, aturan_konsumsi, efek_penggunaan, id_obat_baru, pk_user_recent))
        
        conn.commit()
        print("Obat berhasil ditambahkan dengan data lengkap!")
        
    except Exception as e:
        conn.rollback()
        print(f"Gagal menambah obat: {e}")

def edit_obat():
    print("\n=== EDIT OBAT ===")
    lihat_semua_obat()
    
    try:
        id_obat = int(input("\nMasukkan ID Obat yang akan diedit: "))
        
        # Cek apakah obat exists
        mycursor.execute(f"SELECT EXISTS(SELECT 1 FROM obat WHERE id_obat = {id_obat})")
        if not mycursor.fetchone()[0]:
            print("Obat tidak ditemukan!")
            return
        
        print("\n=== EDIT DATA DASAR OBAT ===")
        print("Kosongkan field jika tidak ingin mengubah")
        nama_baru = input("Nama Obat Baru: ")
        harga_baru = input("Harga Baru: ")
        stok_baru = input("Stok Baru: ")
        
        update_query = "UPDATE obat SET "
        updates = []
        
        if nama_baru.strip():
            updates.append(f"nama_obat = '{nama_baru}'")
        if harga_baru.strip():
            updates.append(f"harga = {float(harga_baru)}")
        if stok_baru.strip():
            updates.append(f"stok = {int(stok_baru)}")
            
        if updates:
            update_query += ", ".join(updates) + f" WHERE id_obat = {id_obat}"
            mycursor.execute(update_query)
        
        # Edit data detail obat
        print("\n=== EDIT DATA DETAIL OBAT ===")
        print("Kosongkan field jika tidak ingin mengubah")
        komposisi_baru = input("Komposisi Baru: ")
        dosis_baru = input("Dosis Baru: ")
        kadaluarsa_baru = input("Tanggal Kadaluarsa Baru (YYYY-MM-DD): ")
        aturan_baru = input("Aturan Konsumsi Baru: ")
        efek_baru = input("Efek Penggunaan Baru: ")
        
        # Cek apakah sudah ada detail_obat
        mycursor.execute(f"SELECT id_detail_obat FROM detail_obat WHERE id_obat = {id_obat}")
        existing_detail = mycursor.fetchone()
        
        if existing_detail:
            # Update detail yang sudah ada
            detail_updates = []
            if komposisi_baru.strip():
                detail_updates.append(f"komposisi = '{komposisi_baru}'")
            if dosis_baru.strip():
                detail_updates.append(f"dosis = '{dosis_baru}'")
            if kadaluarsa_baru.strip():
                detail_updates.append(f"tanggal_kadaluarsa = '{kadaluarsa_baru}'")
            if aturan_baru.strip():
                detail_updates.append(f"aturan_konsumsi = '{aturan_baru}'")
            if efek_baru.strip():
                detail_updates.append(f"efek_penggunaan = '{efek_baru}'")
            
            if detail_updates:
                update_detail_query = f"UPDATE detail_obat SET {', '.join(detail_updates)} WHERE id_obat = {id_obat}"
                mycursor.execute(update_detail_query)
        else:
            # Buat detail baru jika belum ada
            if any([komposisi_baru.strip(), dosis_baru.strip(), kadaluarsa_baru.strip(), aturan_baru.strip(), efek_baru.strip()]):
                mycursor.execute(f"""
                    INSERT INTO detail_obat (komposisi, dosis, tanggal_kadaluarsa, 
                                           aturan_konsumsi, efek_penggunaan, id_obat, id_admin)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """, (komposisi_baru, dosis_baru, kadaluarsa_baru, aturan_baru, efek_baru, id_obat, pk_user_recent))
        
        conn.commit()
        print("Data obat berhasil diupdate!")
            
    except Exception as e:
        conn.rollback()
        print(f"Gagal mengedit obat: {e}")

def buat_transaksi():
    print("\n=== TRANSAKSI PENJUALAN BARU ===")
    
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
                id_obat = int(input("\nID Obat: "))
                quantity = int(input("Jumlah: "))
                
                # Cek stok
                mycursor.execute(f"SELECT stok, harga, nama_obat FROM obat WHERE id_obat = {id_obat}")
                result = mycursor.fetchone()
                
                if not result:
                    print("Obat tidak ditemukan!")
                    continue
                    
                stok, harga, nama_obat = result
                if stok < quantity:
                    print(f"Stok tidak mencukupi! Stok tersedia: {stok}")
                    continue
                
                items.append(('obat', id_obat, quantity, harga, nama_obat))
                total_harga += harga * quantity
                print(f"Ditambahkan: {nama_obat} x{quantity} = Rp{harga * quantity:,}")
                
            elif pilihan == '2':
                lihat_stok_barang_non_obat()
                id_barang = int(input("\nID Barang: "))
                quantity = int(input("Jumlah: "))
                
                # Cek stok
                mycursor.execute(f"SELECT stok, harga, nama_barang FROM barang_non_obat WHERE id_barang_non_obat = {id_barang}")
                result = mycursor.fetchone()
                
                if not result:
                    print("Barang tidak ditemukan!")
                    continue
                    
                stok, harga, nama_barang = result
                if stok < quantity:
                    print(f"Stok tidak mencukupi! Stok tersedia: {stok}")
                    continue
                
                items.append(('barang', id_barang, quantity, harga, nama_barang))
                total_harga += harga * quantity
                print(f"Ditambahkan: {nama_barang} x{quantity} = Rp{harga * quantity:,}")
        
        if not items:
            print("Tidak ada item dalam transaksi!")
            return
        
        print(f"\nTOTAL HARGA: Rp{total_harga:,.2f}")
        konfirmasi = input("\nKonfirmasi transaksi? (y/n): ").lower()
        
        if konfirmasi == 'y':
            # Insert transaksi
            mycursor.execute(f"""
                INSERT INTO transaksi (total_harga, status_transaksi, id_kasir)
                VALUES ({total_harga}, 'Selesai', {pk_user_recent})
                RETURNING id_transaksi
            """)
            id_transaksi = mycursor.fetchone()[0]
            
            # Insert detail transaksi dan update stok
            for item in items:
                item_type, item_id, quantity, harga, nama = item
                
                if item_type == 'obat':
                    mycursor.execute(f"""
                        INSERT INTO detail_transaksi (id_transaksi, id_obat, quantity)
                        VALUES ({id_transaksi}, {item_id}, {quantity})
                    """)
                    mycursor.execute(f"""
                        UPDATE obat SET stok = stok - {quantity} WHERE id_obat = {item_id}
                    """)
                else:
                    mycursor.execute(f"""
                        INSERT INTO detail_transaksi (id_transaksi, id_barang_non_obat, quantity)
                        VALUES ({id_transaksi}, {item_id}, {quantity})
                    """)
                    mycursor.execute(f"""
                        UPDATE barang_non_obat SET stok = stok - {quantity} WHERE id_barang_non_obat = {item_id}
                    """)
            
            conn.commit()
            print(f"\nTransaksi berhasil! ID Transaksi: {id_transaksi}")
            
    except Exception as e:
        conn.rollback()
        print(f"Transaksi gagal: {e}")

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
||               3. Transaksi Penjualan                   ||
||               4. Retur Barang                          ||
||               5. Manajemen Supplier (Lihat & Validasi) ||
||               6. Pembelian ke Supplier (Order)         ||
||               7. Penerimaan Barang                     ||
||               8. Laporan Sistem                        ||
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

def retur_barang():
    print("""
    +==========================================================+
    ||========================================================||
    ||                     RETUR BARANG                       ||
    ||========================================================||
    ||                                                        ||
    ||                1. Buat Retur Baru                      ||
    ||                2. Lihat Riwayat Retur                  ||
    ||                3. Cari Retur                           ||
    ||                0. Kembali                              ||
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
    ||                2. Laporan Retur                        ||
    ||                3. Laporan Pembelian dari Supplier      ||
    ||                4. Laporan Stok Obat                    ||
    ||                5. Laporan Stok Barang Non Obat         ||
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
    ||               1. Lihat Order dari apotek               ||
    ||               2. lihat detail order                    ||
    ||               3. lihat riwayat order                   ||
    ||               4. konfirmasi retur                      ||
    ||               0. Logout                                ||
    ||                                                        ||
    ||========================================================||
    +==========================================================+
    """)

# ==================== FUNGSI PENDAFTARAN ====================
def daftar_admin():
    print("\n=== PENDAFTARAN ADMIN BARU ===")
    
    nama_admin = kekosongan('', 'Nama Admin')
    
    username = ''
    username = kekosongan(username, 'Username')
    mycursor.execute(f"SELECT EXISTS (SELECT 1 FROM admin WHERE username ILIKE '{username}')")
    cek_username = mycursor.fetchone()[0]
    while cek_username:
        print("Username telah digunakan!")
        username = kekosongan(username, 'Username')
        mycursor.execute(f"SELECT EXISTS (SELECT 1 FROM admin WHERE username ILIKE '{username}')")
        cek_username = mycursor.fetchone()[0]
        if not cek_username:
            print("Username bisa digunakan!")
            break
    
    password = kekosongan('', 'Password')
    
    try:
        mycursor.execute(f"""
            INSERT INTO admin (nama_admin, username, password, status_aktif)
            VALUES ('{nama_admin}', '{username}', '{password}', 'Y')
        """)
        conn.commit()
        print("\nPendaftaran admin berhasil!")
        input("Tekan enter untuk melanjutkan...")
    except Exception as e:
        conn.rollback()
        print(f"Gagal mendaftar: {e}")
        input("Tekan enter untuk melanjutkan...")

def daftar_kasir():
    print("\n=== PENDAFTARAN KASIR BARU ===")
    
    nama_kasir = kekosongan('', 'Nama Kasir')
    
    username = ''
    username = kekosongan(username, 'Username')
    mycursor.execute(f"SELECT EXISTS (SELECT 1 FROM kasir WHERE username ILIKE '{username}')")
    cek_username = mycursor.fetchone()[0]
    while cek_username:
        print("Username telah digunakan!")
        username = kekosongan(username, 'Username')
        mycursor.execute(f"SELECT EXISTS (SELECT 1 FROM kasir WHERE username ILIKE '{username}')")
        cek_username = mycursor.fetchone()[0]
        if not cek_username:
            print("Username bisa digunakan!")
            break
    
    password = kekosongan('', 'Password')
    
    try:
        mycursor.execute(f"""
            INSERT INTO kasir (nama_kasir, username, password)
            VALUES ('{nama_kasir}', '{username}', '{password}')
        """)
        conn.commit()
        print("\nPendaftaran kasir berhasil!")
        input("Tekan enter untuk melanjutkan...")
    except Exception as e:
        conn.rollback()
        print(f"Gagal mendaftar: {e}")
        input("Tekan enter untuk melanjutkan...")

def daftar_supplier():
    print("\n=== PENDAFTARAN SUPPLIER BARU ===")
    
    nama_supplier = kekosongan('', 'Nama Supplier')
    
    username = ''
    username = kekosongan(username, 'Username')
    mycursor.execute(f"SELECT EXISTS (SELECT 1 FROM supplier WHERE username ILIKE '{username}')")
    cek_username = mycursor.fetchone()[0]
    while cek_username:
        print("Username telah digunakan!")
        username = kekosongan(username, 'Username')
        mycursor.execute(f"SELECT EXISTS (SELECT 1 FROM supplier WHERE username ILIKE '{username}')")
        cek_username = mycursor.fetchone()[0]
        if not cek_username:
            print("Username bisa digunakan!")
            break
    
    password = kekosongan('', 'Password')
    kontak = kekosongan('', 'Kontak')
    jenis_supplier = kekosongan('', 'Jenis Supplier')
    
    # Data alamat sederhana
    print("\n=== DATA ALAMAT SUPPLIER ===")
    jalan = kekosongan('', 'Jalan')
    kecamatan = kekosongan('', 'Kecamatan')
    
    try:
        # Buat data alamat sederhana
        mycursor.execute(f"INSERT INTO kecamatan (nama_kecamatan) VALUES ('{kecamatan}') RETURNING id_kecamatan")
        id_kecamatan = mycursor.fetchone()[0]
        
        mycursor.execute(f"INSERT INTO alamat (jalan, id_kecamatan) VALUES ('{jalan}', {id_kecamatan}) RETURNING id_alamat")
        id_alamat = mycursor.fetchone()[0]
        
        mycursor.execute(f"""
            INSERT INTO supplier (nama_supplier, id_alamat, kontak, jenis_supplier, username, password)
            VALUES ('{nama_supplier}', {id_alamat}, '{kontak}', '{jenis_supplier}', '{username}', '{password}')
        """)
        
        conn.commit()
        print("\nPendaftaran supplier berhasil!")
        input("Tekan enter untuk melanjutkan...")
    except Exception as e:
        conn.rollback()
        print(f"Gagal mendaftar: {e}")
        input("Tekan enter untuk melanjutkan...")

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
    mycursor.execute(f"SELECT EXISTS (SELECT 1 FROM {role} WHERE username ILIKE '{username}')")
    cek_keberadaan = mycursor.fetchone()[0]
    
    while not cek_keberadaan:
        print("Username tidak terdaftar!")
        username = input("username: ")
        mycursor.execute(f"SELECT EXISTS (SELECT 1 FROM {role} WHERE username ILIKE '{username}')")
        cek_keberadaan = mycursor.fetchone()[0]
        if cek_keberadaan:
            print("\nusername benar!\n")
            break

    password = input("password: ")
    
    if role == 'admin':
        mycursor.execute(f"SELECT password, id_admin, nama_admin FROM admin WHERE username ILIKE '{username}'")
    elif role == 'kasir':
        mycursor.execute(f"SELECT password, id_kasir, nama_kasir FROM kasir WHERE username ILIKE '{username}'")
    elif role == 'supplier':
        mycursor.execute(f"SELECT password, id_supplier, nama_supplier FROM supplier WHERE username ILIKE '{username}'")
    
    result = mycursor.fetchone()
    cek_password = result[0]
    
    while password != cek_password:
        print("PASSWORD SALAH!")
        password = input("password: ")
        if role == 'admin':
            mycursor.execute(f"SELECT password FROM admin WHERE username ILIKE '{username}'")
        elif role == 'kasir':
            mycursor.execute(f"SELECT password FROM kasir WHERE username ILIKE '{username}'")
        elif role == 'supplier':
            mycursor.execute(f"SELECT password FROM supplier WHERE username ILIKE '{username}'")
        cek_password = mycursor.fetchone()[0]
        if password == cek_password:
            print("password benar!")
    
    user_recent = username
    role_user = role
    pk_user_recent = result[1]
    nama_user = result[2]
    
    print('LOGIN BERHASIL!')
    input("Tekan enter untuk melanjutkan...")
    return username

# ==================== FUNGSI MENU UTAMA ====================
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
            print("Fitur hapus obat akan diimplementasikan...")
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '5':
            cari_obat()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '6':
            lihat_detail_obat()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '7':
            print("Fitur perbarui detail obat akan diimplementasikan...")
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
            print("Fitur hapus barang non obat akan diimplementasikan...")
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

def halaman_admin():
    while True:
        menu_admin()
        pilihan = input("Pilih menu (0-8): ")
        
        if pilihan == '1':
            kelola_obat()
        elif pilihan == '2':
            kelola_barang_non_obat()
        elif pilihan == '3':
            buat_transaksi()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '4':
            kelola_retur()
        elif pilihan == '5':
            lihat_supplier()
            input("\nTekan Enter untuk melanjutkan...")
        elif pilihan == '6':
            kelola_pembelian_supplier()
        elif pilihan == '7':
            kelola_penerimaan_barang()
        elif pilihan == '8':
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
        pilihan = input("Pilih menu (0-4): ")
        
        if pilihan == '0':
            break
        else:
            print("Fitur supplier akan diimplementasikan...")
            input("\nTekan Enter untuk melanjutkan...")

# ==================== MAIN PROGRAM ====================
def login():
    while True:
        login_menu()
        pilihan = input("Pilih menu (1-5): ")
        
        if pilihan == '1':
            login_function('admin')
            halaman_admin()
        elif pilihan == '2':
            login_function('kasir')
            halaman_kasir()
        elif pilihan == '3':
            login_function('supplier')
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