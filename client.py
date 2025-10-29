import grpc
import calculator_pb2
import calculator_pb2_grpc
import sys

def run():
    channel = None
    try:
        channel = grpc.insecure_channel('localhost:50051')
        stub = calculator_pb2_grpc.CalculatorStub(channel)
        
        print("✅ Cliente gRPC conectado!")
        print("📝 Digite operações no formato: numero operador numero")
        print("   Exemplo: 5 + 3")
        print("   Operadores: + - * /")
        print("   Digite 'sair' para encerrar\n")
        
        while True:
            try:
                entrada = input("➡️  Digite uma operação: ").strip()
                
                if entrada.lower() in ['sair', 'exit', 'quit']:
                    print("\n👋 Cliente encerrado!")
                    break
                
                partes = entrada.split()
                if len(partes) != 3:
                    print("❌ Formato inválido. Use: numero operador numero")
                    continue
                    
                a = float(partes[0])
                op = partes[1]
                b = float(partes[2])
                
                if op == '+':
                    response = stub.Add(calculator_pb2.Numbers(a=a, b=b))
                elif op == '-':
                    response = stub.Subtract(calculator_pb2.Numbers(a=a, b=b))
                elif op == '*':
                    response = stub.Multiply(calculator_pb2.Numbers(a=a, b=b))
                elif op == '/':
                    response = stub.Divide(calculator_pb2.Numbers(a=a, b=b))
                else:
                    print("❌ Operador inválido. Use: + - * /")
                    continue
                
                print(f"📊 Resultado: {response.message}")
                
            except grpc.RpcError as e:
                print(f"❌ Erro de conexão com servidor: {e.details()}")
                break
            except ValueError:
                print("❌ Erro: números inválidos")
            except Exception as e:
                print(f"❌ Erro: {e}")
                
    except KeyboardInterrupt:
        print("\n👋 Cliente encerrado!")
    except Exception as e:
        print(f"❌ Erro ao conectar: {e}")
    finally:
        if channel:
            channel.close()

if __name__ == '__main__':
    run()