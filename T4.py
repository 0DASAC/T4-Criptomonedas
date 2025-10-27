from io import BytesIO
from base58 import *
from op import *
from ecc import *
from email.headerregistry import Address

from txWithP2SH import *
from scriptSimplified import *

# Parte 1
# ===========================================================================
secret1 = hash256(b'IIC3272JoseMiguel1')
secret2 = hash256(b'IIC3272JoseMiguel2')

address_1 = "miLNNCuE745qtryfoDsRHvMUHuy6G9NYmk"
address_2 = "mzq1T2ox6mvrSantGXuXqpYqPPQE7TTRUF"

txid1_hex = "8099bc4b87267f0300f9e80b033bbdf402e2135478f1b24f7051cf1f53b6e968"
vout1 = 0
amount1_sats = 191_144   # 0.00191144 BTC

txid2_hex = "4126501c9a3b57ace5928755b6e5f4abb3b2225f26c5d08e7e9ceb14ec575540"
vout2 = 1
amount2_sats = 236_643   # 0.00236643 BTC

# Parte 2
# ===========================================================================

# Monto de salida
send_sats = amount1_sats + amount2_sats - 2000

# 1) Construir inputs (¡ojo con endianness del txid!):
prev_tx1 = bytes.fromhex(txid1_hex)  # big-endian, tal como en el explorer
prev_tx2 = bytes.fromhex(txid2_hex)
tx_ins = [TxIn(prev_tx1, vout1), TxIn(prev_tx2, vout2)]

# 3) Construir output P2PKH a address_2:
spk_dest = p2pkh_script_from_address(address_2)
tx_outs = [TxOut(send_sats, spk_dest)]

# 4) Armar tx (testnet=True):
newTx = Tx(1, tx_ins, tx_outs, 0, testnet=True)

# 5) Firmar cada input con la clave que controla address_1 (secret1):
priv1 = PrivateKey(int(secret1.hex(), 16))
# Para P2PKH, el sig_hash usa el scriptPubKey de la UTXO gastada (address_1):
spk_source = p2pkh_script_from_address(address_1)

for i in range(len(tx_ins)):
    # Tu Tx.sign_input ya soporta P2PKH; pasa el redeem_script=None (default)
    # Si tu sign_input requiere el script fuente, puedes usar:
    # newTx.sign_input(i, priv1, redeem_script=None)
    # y la verificación usará tx_in.script_pubkey() internamente.
    ok = newTx.sign_input(i, priv1)  # P2PKH
    assert ok, f"Firma del input {i} inválida"

# 6) Verificar y exportar hex:
print("Fee (sats):", newTx.fee())              # debería ~2000
print("Tx válida?:", newTx.verify())           # True si todo OK
raw_hex = newTx.serialize().hex()
print("RAW TX HEX:", raw_hex)
print("TXID:", newTx.id())

tx3 = "c45597caaea0ea409e1f2f4c4616fe2d36d72d464b0f1969dd1b2820d8656993"
# RAW TX HEX: 010000000268e9b6531fcf51704fb2f1785413e202f4bd3b030be8f900037f26874bbc9980000000006b483045022100cb184ade54e17480ad904e1dd3a7a2f2122b681319b462e3eaa29d3461c2ea5a02207a0739649b7823abd097c5345977aaa75b8041ecc0dc506e771ad4b0834f9779012102c7c99018e359fd26d6be4910e84747862cb33f75233025edbe7421bd1522ea94ffffffff405557ec14eb9c7e8ed0c5265f22b2b3abf4e5b6558792e5ac573b9a1c502641010000006a473044022000cc67bd76918354e2f3ca515f7d67bdf35f5c66a2b204bdcf41841257170dca02203f5c3c0d10d54adf2516bf4828c9f0af9bbaf627c228efa4906a1f840dd57bd3012102c7c99018e359fd26d6be4910e84747862cb33f75233025edbe7421bd1522ea94ffffffff013b7f0600000000001976a914d3d482bcbf3c07034ddfb501430736016e57247a88ac00000000
