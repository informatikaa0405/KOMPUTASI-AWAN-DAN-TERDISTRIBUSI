"""Publisher event pembayaran ke RabbitMQ tanpa menunggu consumer."""
import json
import time
import pika

QUEUE_NAME = "pembayaran_berhasil"


def main():
    parameters = pika.ConnectionParameters(host="localhost", port=5672, heartbeat=30, blocked_connection_timeout=30)
    connection = pika.BlockingConnection(parameters)
    try:
        channel = connection.channel()
        channel.queue_declare(queue=QUEUE_NAME, durable=True)
        channel.confirm_delivery()

        for i in range(1, 4):
            pesan = {"user_id": f"user{i}", "jumlah": 20000 * i, "timestamp": time.time()}
            terkirim = channel.basic_publish(
                exchange="",
                routing_key=QUEUE_NAME,
                body=json.dumps(pesan).encode("utf-8"),
                properties=pika.BasicProperties(delivery_mode=pika.DeliveryMode.Persistent,
                                                content_type="application/json"),
                mandatory=True,
            )
            if not terkirim:
                raise RuntimeError("Broker tidak mengonfirmasi pesan.")
            print(f"Event terkirim: {pesan}")
            time.sleep(1)
    finally:
        if connection.is_open:
            connection.close()
    print("Publisher selesai mengirim event.")


if __name__ == "__main__":
    main()
