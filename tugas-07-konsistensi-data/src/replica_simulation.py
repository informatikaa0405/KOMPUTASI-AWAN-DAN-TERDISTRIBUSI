"""Simulasi replikasi saldo Jakarta-Bandung dan Read-Your-Writes."""
from __future__ import annotations

import threading
import time

REPLICATION_DELAY = 2.0


class Replica:
    def __init__(self, name: str):
        self.name = name
        self.saldo: dict[str, float] = {}
        self.last_write_version: dict[str, int] = {}
        self._lock = threading.RLock()

    def write(self, user_id: str, saldo_baru: float, version: int) -> None:
        """Terapkan versi terbaru saja agar replikasi lama tak menimpa data baru."""
        with self._lock:
            current_version = self.last_write_version.get(user_id, 0)
            if version < current_version:
                print(f"[{self.name}] Abaikan versi usang {version}; versi saat ini {current_version}")
                return
            self.saldo[user_id] = saldo_baru
            self.last_write_version[user_id] = version
            print(f"[{self.name}] WRITE saldo {user_id} = {saldo_baru:.0f} (versi {version})")

    def read(self, user_id: str) -> float:
        with self._lock:
            return self.saldo.get(user_id, 0.0)

    def read_version(self, user_id: str) -> int:
        with self._lock:
            return self.last_write_version.get(user_id, 0)


class ReplicationSystem:
    def __init__(self):
        self.jakarta = Replica("Jakarta")
        self.bandung = Replica("Bandung")
        self.version_counter = 0
        self._version_lock = threading.Lock()
        self._replication_timers: list[threading.Timer] = []

    def top_up(self, user_id: str, jumlah: float) -> int:
        """Tulis top-up ke primary Jakarta dan jadwalkan replikasi tertunda."""
        if jumlah <= 0:
            raise ValueError("Jumlah top-up harus lebih besar dari nol.")
        with self._version_lock:
            self.version_counter += 1
            version = self.version_counter
            saldo_baru = self.jakarta.read(user_id) + jumlah
            self.jakarta.write(user_id, saldo_baru, version)

        timer = threading.Timer(
            REPLICATION_DELAY,
            self.bandung.write,
            args=(user_id, saldo_baru, version),
        )
        timer.daemon = True
        timer.start()
        self._replication_timers.append(timer)
        print(f"[Replikasi] versi {version} dijadwalkan ke Bandung dalam {REPLICATION_DELAY:.1f} detik")
        return version

    def baca_saldo_naif(self, user_id: str, server: str) -> float:
        """Baca langsung dari replika yang diminta, walau datanya mungkin usang."""
        replica = self.jakarta if server == "Jakarta" else self.bandung
        return replica.read(user_id)

    def baca_saldo_read_your_writes(
        self, user_id: str, server: str, versi_minimal: int
    ) -> float:
        """Penuhi token versi klien; arahkan ke primary bila replika tertinggal."""
        replica = self.jakarta if server == "Jakarta" else self.bandung
        replica_version = replica.read_version(user_id)
        if replica_version >= versi_minimal:
            print(
                f"[RYW] Baca dari {replica.name}: versi {replica_version} "
                f">= versi minimum {versi_minimal}"
            )
            return replica.read(user_id)

        print(
            f"[RYW] {replica.name} masih versi {replica_version}; "
            f"dialihkan ke Jakarta (versi {self.jakarta.read_version(user_id)})"
        )
        primary_version = self.jakarta.read_version(user_id)
        if primary_version < versi_minimal:
            raise RuntimeError("Primary belum mencapai versi minimum yang diminta klien.")
        return self.jakarta.read(user_id)

    def tunggu_replikasi(self) -> None:
        """Tunggu semua timer agar proses demo selesai dengan rapi."""
        for timer in self._replication_timers:
            timer.join()


def main() -> None:
    system = ReplicationSystem()
    user_id = "user1"

    print("=== Skenario NAIF (tanpa Read-Your-Writes) ===")
    system.top_up(user_id, 50000)
    time.sleep(0.5)
    saldo_stale = system.baca_saldo_naif(user_id, "Bandung")
    print("Baca saldo dari Bandung (naif):", f"Rp{saldo_stale:,.0f}")
    print("-> Bandung masih menampilkan saldo lama karena replikasi belum tiba.")

    time.sleep(REPLICATION_DELAY)
    print("Saldo Bandung setelah replikasi:", f"Rp{system.baca_saldo_naif(user_id, 'Bandung'):,.0f}")

    print("\n=== Skenario dengan Read-Your-Writes ===")
    versi_terakhir = system.top_up(user_id, 20000)
    saldo_ryw = system.baca_saldo_read_your_writes(
        user_id, "Bandung", versi_minimal=versi_terakhir
    )
    print("Saldo yang dilihat pelanggan setelah top-up:", f"Rp{saldo_ryw:,.0f}")
    print("Versi minimum klien:", versi_terakhir)
    print("Hasil: klien melihat saldo terbarunya walau Bandung belum menerima replikasi.")
    system.tunggu_replikasi()


if __name__ == "__main__":
    main()
