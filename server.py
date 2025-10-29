import grpc
from concurrent import futures
import signal
import sys
import threading
import calculator_pb2
import calculator_pb2_grpc
from datetime import datetime

class CalculatorServicer(calculator_pb2_grpc.CalculatorServicer):
    def __init__(self):
        self.client_counter = 0
        self.client_ids = {}
        self.lock = threading.Lock()
    
    def _get_client_id(self, peer):
        with self.lock:
            if peer not in self.client_ids:
                self.client_counter += 1
                self.client_ids[peer] = self.client_counter
                print(f"[{datetime.now().strftime('%H:%M:%S')}] Novo cliente conectado: Cliente {self.client_counter}")
            return self.client_ids[peer]
    
    def Add(self, request, context):
        client_id = self._get_client_id(context.peer())
        result = request.a + request.b
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Cliente {client_id}: {request.a} + {request.b} = {result}")
        return calculator_pb2.Result(value=result, message=f"{request.a} + {request.b} = {result}")
    
    def Subtract(self, request, context):
        client_id = self._get_client_id(context.peer())
        result = request.a - request.b
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Cliente {client_id}: {request.a} - {request.b} = {result}")
        return calculator_pb2.Result(value=result, message=f"{request.a} - {request.b} = {result}")
    
    def Multiply(self, request, context):
        client_id = self._get_client_id(context.peer())
        result = request.a * request.b
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Cliente {client_id}: {request.a} * {request.b} = {result}")
        return calculator_pb2.Result(value=result, message=f"{request.a} * {request.b} = {result}")
    
    def Divide(self, request, context):
        client_id = self._get_client_id(context.peer())
        if request.b == 0:
            print(f"[{datetime.now().strftime('%H:%M:%S')}] Cliente {client_id}: {request.a} / {request.b} = ERRO (divisão por zero)")
            return calculator_pb2.Result(value=0, message="Erro: Divisão por zero")
        result = request.a / request.b
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Cliente {client_id}: {request.a} / {request.b} = {result}")
        return calculator_pb2.Result(value=result, message=f"{request.a} / {request.b} = {result}")

def signal_handler(sig, frame):
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Servidor gRPC encerrado!")
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Total de clientes conectados: {servicer.client_counter}")
    sys.exit(0)

def serve():
    global servicer
    signal.signal(signal.SIGINT, signal_handler)
    
    servicer = CalculatorServicer()
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    calculator_pb2_grpc.add_CalculatorServicer_to_server(servicer, server)
    server.add_insecure_port('[::]:50051')
    server.start()
    
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Servidor gRPC rodando na porta 50051")
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Aguardando conexões de clientes...")
    print("Pressione Ctrl+C para encerrar o servidor\n")
    
    try:
        server.wait_for_termination()
    except KeyboardInterrupt:
        print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Servidor gRPC encerrado!")
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Total de clientes conectados: {servicer.client_counter}")
        server.stop(0)

if __name__ == '__main__':
    serve()