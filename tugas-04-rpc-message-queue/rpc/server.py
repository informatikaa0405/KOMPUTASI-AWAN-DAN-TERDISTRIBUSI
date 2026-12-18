"""RPC server simulasi modul Pembayaran FoodGo."""
from xmlrpc.server import SimpleXMLRPCServer

saldo_user = {
    "user1": 50000,
    "user2": 120000,
}


def cek_saldo(user_id: str) -> float:
    """Mengembalikan saldo; akun yang tidak dikenal dianggap bersaldo nol."""
    return saldo_user.get(user_id, 0)


def proses_pembayaran(user_id: str, jumlah: float) -> dict:
    """Memproses pembayaran jika akun dikenal, nominal positif, dan saldo cukup."""
    if user_id not in saldo_user:
        return {"status": "gagal", "pesan": "Akun tidak ditemukan", "saldo_akhir": 0}
    if jumlah <= 0:
        return {"status": "gagal", "pesan": "Jumlah harus lebih dari nol", "saldo_akhir": saldo_user[user_id]}
    if saldo_user[user_id] < jumlah:
        return {"status": "gagal", "pesan": "Saldo tidak cukup", "saldo_akhir": saldo_user[user_id]}

    saldo_user[user_id] -= jumlah
    return {"status": "sukses", "pesan": "Pembayaran berhasil", "saldo_akhir": saldo_user[user_id]}


def main():
    with SimpleXMLRPCServer(("127.0.0.1", 8000), allow_none=True, logRequests=True) as server:
        server.register_function(cek_saldo, "cek_saldo")
        server.register_function(proses_pembayaran, "proses_pembayaran")
        print("RPC server modul Pembayaran berjalan di http://127.0.0.1:8000")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nRPC server dihentikan.")


if __name__ == "__main__":
    main()
