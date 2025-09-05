#!/usr/bin/env python3
"""
Script para testar e debugar o problema de variação dos KPIs
"""

import requests
import json

def test_variacao():
    """Testa a variação entre agosto e julho 2025"""
    
    print("=== TESTE DE VARIAÇÃO DOS KPIs ===\n")
    
    try:
        # Testar agosto 2025
        print("1. Buscando dados de AGOSTO 2025...")
        response_agosto = requests.get('http://localhost:5000/api/dashboard?data_inicio=01/08/2025&data_fim=31/08/2025')
        
        if response_agosto.status_code != 200:
            print(f"Erro ao buscar agosto: {response_agosto.status_code}")
            return
            
        data_agosto = response_agosto.json()
        
        # Testar julho 2025
        print("2. Buscando dados de JULHO 2025...")
        response_julho = requests.get('http://localhost:5000/api/dashboard?data_inicio=01/07/2025&data_fim=31/07/2025')
        
        if response_julho.status_code != 200:
            print(f"Erro ao buscar julho: {response_julho.status_code}")
            return
            
        data_julho = response_julho.json()
        
        # Extrair valores
        agosto_total = data_agosto['comparacao']['total_vendido']['atual']
        julho_total = data_julho['comparacao']['total_vendido']['atual']
        
        # Calcular variação correta
        variacao_correta = ((agosto_total - julho_total) / julho_total) * 100
        
        print("\n=== RESULTADOS ===")
        print(f"Agosto 2025: R$ {agosto_total:,.2f} ({data_agosto['kpis']['total_vendido']})")
        print(f"Julho 2025:  R$ {julho_total:,.2f} ({data_julho['kpis']['total_vendido']})")
        print(f"Variação correta: {variacao_correta:.2f}%")
        print(f"Variação do sistema: {data_agosto['comparacao']['total_vendido']['variacao']:.2f}%")
        
        # Comparar com o que o sistema está retornando
        agosto_comparacao = data_agosto['comparacao']['total_vendido']
        print(f"\n=== COMPARAÇÃO DO SISTEMA (AGOSTO) ===")
        print(f"Atual: R$ {agosto_comparacao['atual']:,.2f}")
        print(f"Anterior: R$ {agosto_comparacao['anterior']:,.2f}")
        print(f"Período anterior: {data_agosto['comparacao']['periodo_anterior']}")
        
        # Verificar se há discrepância
        if abs(variacao_correta - data_agosto['comparacao']['total_vendido']['variacao']) > 1:
            print("\n❌ PROBLEMA ENCONTRADO!")
            print(f"O sistema está comparando agosto ({agosto_total:,.2f}) com {agosto_comparacao['anterior']:,.2f}")
            print(f"Mas deveria comparar com julho completo ({julho_total:,.2f})")
        else:
            print("\n✅ Cálculo está correto!")
            
    except Exception as e:
        print(f"Erro: {e}")

if __name__ == '__main__':
    test_variacao()
