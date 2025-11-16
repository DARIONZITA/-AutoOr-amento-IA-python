"""
Teste para validar o ajuste de rigor quando especificacoes_minimas está vazio.
"""
import json
from query_builder import gerar_queries_itens

# Simular o brief do caso real (iPhone com rigor=5 mas sem specs)
brief_iphone = {
    "itens_a_comprar": [
        {
            "nome": "iPhone 16 Pro",
            "prioridade": "alta",
            "categoria": "Hardware de Posto de Trabalho",
            "especificacoes_minimas": {},  # VAZIO - problema original
            "justificativa": "Dispositivo móvel para comunicação e produtividade",
            "tags": [],
            "alternativas": [],
            "quantidade": 12,
            "orcamento_estimado": 0,
            "preferencias_usuario": [],
            "rigor": 5  # ALTO - problema original
        }
    ]
}

print("=" * 70)
print("🧪 TESTE: Ajuste de rigor quando especificacoes_minimas vazio")
print("=" * 70)

# Gerar queries
queries = gerar_queries_itens(brief_iphone)

print("\n📋 BRIEF ORIGINAL:")
print(f"   - Item: iPhone 16 Pro")
print(f"   - Rigor original: 5 (muito alto)")
print(f"   - Especificações mínimas: {{}} (vazio)")

print("\n🔧 QUERY GERADA:")
for q in queries:
    print(f"   - ID: {q['id']}")
    print(f"   - Query: {q['query']}")
    print(f"   - Rigor ajustado: {q['rigor']}")
    print(f"   - Filtros: {json.dumps(q['filtros'], ensure_ascii=False)}")
    print(f"   - Quantidade: {q['quantidade']}")

print("\n✅ RESULTADO ESPERADO:")
print("   - Rigor deve ser limitado a 2 (em vez de 5)")
print("   - Isso permite que a LLM aceite candidatos por match de nome/modelo")
print("   - Sem exigir especificações técnicas que não foram fornecidas")

if queries[0]["rigor"] == 2:
    print("\n🎉 TESTE PASSOU! Rigor foi corretamente limitado a 2.")
else:
    print(f"\n❌ TESTE FALHOU! Rigor={queries[0]['rigor']}, esperado=2")

print("\n" + "=" * 70)
