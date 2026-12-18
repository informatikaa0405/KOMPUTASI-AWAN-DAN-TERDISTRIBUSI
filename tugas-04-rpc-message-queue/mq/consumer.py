"""Consumer event pembayaran untuk modul Kurir/Notifikasi."""
import json
import pika

QUEUE_NAME = "pembayaran_berhasil"


def callback(ch, method, properties, body):
    try:
        pesan = json.loads(body.decode("utf-8"))
        user_id = pesan["user_id"]
        jumlah = pesan["jumlah"]
        print(f"Kurir menerima notifikasi pembayaran untuk {user_id} sejumlah Rp{jumlah:,.0f}")
        # Hapus dari antrean hanya setelah pemrosesan berhasil.
        ch.basic_ack(delivery_tag=method.delivery_tag)
    except (ValueError, KeyError, TypeError, UnicodeDecodeError) as exc:
        print(f"Pesan tidak valid, dikembalikan ke antrean: {exc}")
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)


def main():
    parameters = pika.ConnectionParameters(host="localhost", port=5672, heartbeat=30, blocked_connection_timeout=30)
    connection = pika.BlockingConnection(parameters)
    try:
        channel = connection.channel()
        channel.queue_declare(queue=QUEUE_NAME, durable=True)
        channel.basic_qos(prefetch_count=1)
        channel.basic_consume(queue=QUEUE_NAME, on_message_callback=callback, auto_ack=False)
        print(f"Menunggu event dari antrean '{QUEUE_NAME}'... (Ctrl+C untuk berhenti)")
        channel.start_consuming()
    except KeyboardInterrupt:
        print("\nConsumer dihentikan.")
    finally:
        if connection.is_open:
            connection.close()


if __name__ == "__main__":
    main()
