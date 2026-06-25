from Crypto.PublicKey import RSA

# Generate 2048-bit RSA key pair
key = RSA.generate(2048)

# Export private and public keys
private_key = key.export_key()
public_key = key.publickey().export_key()

# Save the private key to a file
with open("private_key.pem", "wb") as f:
    f.write(private_key)

# Save the public key to a file
with open("public_key.pem", "wb") as f:
    f.write(public_key)

print("Keys generated and saved as 'private_key.pem' and 'public_key.pem'.")
