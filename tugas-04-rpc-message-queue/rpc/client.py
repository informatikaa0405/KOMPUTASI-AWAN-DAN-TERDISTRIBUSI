"""RPC client simulasi modul Pesanan FoodGo."""
import time
import xmlrpc.client

SERVER_URL = "http://127.0.0.1:8000"


def main():
    proxy = xmlrpc.client.ServerProxy(SERVER_URL, allow_none=True)
    print("Memanggil cek_saldo('user1') ... menunggu respons sinkron")
    start = time.perf_counter()
    try:
        saldo = proxy.cek_saldo("user1")
        elapsed = time.perf_counter() - start
        print(f"Saldo user1: Rp{saldo:,.0f} (respons diterima dalam {elapsed:.4f} detik)")

        print("Memanggil proses_pembayaran('user1', 20000) ...")
        hasil = proxy.proses_pembayaran("user1", 20000)
        print(f"Hasil pembayaran: {hasil}")
        print(f"Saldo setelah pembayaran: Rp{proxy.cek_saldo('user1'):,.0f}")
    except (ConnectionRefusedError, OSError) as exc:
        print(f"Tidak dapat terhubung ke server RPC di {SERVER_URL}: {exc}")
    except xmlrpc.client.Fault as exc:
        print(f"Server mengembalikan XML-RPC fault: {exc}")


if __name__ == "__main__":
    main()
