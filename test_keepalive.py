"""
Script de teste para o sistema Keep-Alive do Hugging Face Space
"""
import requests
import time
import json
from datetime import datetime

# URL base da API (ajustar conforme necessário)
BASE_URL = "http://localhost:5001"

def print_separator():
    print("\n" + "="*70 + "\n")

def test_keepalive_status():
    """Testa o endpoint de status do keep-alive"""
    print("🔍 Testando endpoint /keepalive/status...")
    
    try:
        response = requests.get(f"{BASE_URL}/keepalive/status")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Status obtido com sucesso:")
            print(json.dumps(data, indent=2))
            
            # Validar campos importantes
            assert "enabled" in data, "Campo 'enabled' ausente"
            assert "running" in data, "Campo 'running' ausente"
            assert "interval_hours" in data, "Campo 'interval_hours' ausente"
            
            if data["enabled"]:
                print(f"\n✅ Keep-alive está HABILITADO")
                print(f"   Intervalo: {data['interval_hours']}h")
                print(f"   Total de pings: {data.get('total_pings', 0)}")
                print(f"   Total de falhas: {data.get('total_failures', 0)}")
                
                if data.get('last_ping_time'):
                    print(f"   Último ping: {data['last_ping_time']}")
                    print(f"   Sucesso: {'✅' if data.get('last_ping_success') else '❌'}")
            else:
                print(f"\n⚠️ Keep-alive está DESABILITADO")
            
            return True
        else:
            print(f"❌ Erro: Status {response.status_code}")
            print(response.text)
            return False
            
    except Exception as e:
        print(f"❌ Erro ao testar status: {e}")
        return False

def test_force_ping():
    """Testa o ping forçado"""
    print("🏓 Testando ping forçado...")
    
    try:
        print("Enviando requisição POST /keepalive/ping...")
        start_time = time.time()
        
        response = requests.post(f"{BASE_URL}/keepalive/ping")
        
        elapsed = time.time() - start_time
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Ping executado em {elapsed:.2f}s")
            print(json.dumps(data, indent=2))
            
            if data.get("success"):
                print("\n✅ Ping foi BEM-SUCEDIDO!")
            else:
                print("\n❌ Ping FALHOU!")
            
            return data.get("success", False)
        else:
            print(f"❌ Erro: Status {response.status_code}")
            print(response.text)
            return False
            
    except Exception as e:
        print(f"❌ Erro ao testar ping forçado: {e}")
        return False

def test_health_check():
    """Testa o health check que inclui keep-alive"""
    print("🏥 Testando endpoint /health...")
    
    try:
        response = requests.get(f"{BASE_URL}/health")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Health check obtido com sucesso:")
            
            services = data.get("services", {})
            print("\nServiços:")
            for service, status in services.items():
                if service == "hf_keepalive" and isinstance(status, dict):
                    print(f"  - {service}:")
                    print(f"      enabled: {status.get('enabled')}")
                    print(f"      running: {status.get('running')}")
                else:
                    status_icon = "✅" if status else "❌"
                    print(f"  - {service}: {status_icon}")
            
            return True
        else:
            print(f"❌ Erro: Status {response.status_code}")
            print(response.text)
            return False
            
    except Exception as e:
        print(f"❌ Erro ao testar health check: {e}")
        return False

def run_all_tests():
    """Executa todos os testes"""
    print("🧪 Iniciando testes do Keep-Alive")
    print(f"URL base: {BASE_URL}")
    print(f"Timestamp: {datetime.now().isoformat()}")
    
    print_separator()
    
    results = {}
    
    # Teste 1: Health Check
    results["health_check"] = test_health_check()
    print_separator()
    
    # Teste 2: Status do Keep-Alive
    results["keepalive_status"] = test_keepalive_status()
    print_separator()
    
    # Teste 3: Ping Forçado
    print("⚠️ Este teste vai enviar um ping real ao Hugging Face Space")
    print("Pode demorar alguns segundos...")
    input("Pressione ENTER para continuar ou Ctrl+C para pular...")
    results["force_ping"] = test_force_ping()
    print_separator()
    
    # Resumo
    print("📊 RESUMO DOS TESTES")
    print("-" * 70)
    
    total = len(results)
    passed = sum(1 for v in results.values() if v)
    
    for test_name, passed_test in results.items():
        status = "✅ PASSOU" if passed_test else "❌ FALHOU"
        print(f"{test_name:30s}: {status}")
    
    print("-" * 70)
    print(f"Total: {passed}/{total} testes passaram")
    
    if passed == total:
        print("\n🎉 Todos os testes passaram!")
        return 0
    else:
        print(f"\n⚠️ {total - passed} teste(s) falharam")
        return 1

if __name__ == "__main__":
    import sys
    
    # Permitir URL customizada via argumento
    if len(sys.argv) > 1:
        BASE_URL = sys.argv[1]
    
    try:
        exit_code = run_all_tests()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\n⚠️ Testes interrompidos pelo usuário")
        sys.exit(130)
    except Exception as e:
        print(f"\n\n❌ Erro crítico: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
