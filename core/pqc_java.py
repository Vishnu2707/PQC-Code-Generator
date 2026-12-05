"""Java examples using Bouncy Castle JCA services."""

COMPOSITE = "ml-dsa-65-ed25519"
COMPOSITE_LABEL = "ML-DSA-65 + Ed25519 (RFC 10073)"

KEM = """import java.security.KeyPairGenerator;
import java.security.Security;
import java.security.MessageDigest;
import javax.crypto.KEM;
import org.bouncycastle.jce.provider.BouncyCastleProvider;

class Main {
    static boolean roundTrip() throws Exception {
        var provider = new BouncyCastleProvider();
        Security.addProvider(provider);
        var recipient = KeyPairGenerator.getInstance("MECHANISM", provider).generateKeyPair();
        var kem = KEM.getInstance("MECHANISM", provider);
        var encapsulated = kem.newEncapsulator(recipient.getPublic()).encapsulate();
        var recovered = kem.newDecapsulator(recipient.getPrivate())
                           .decapsulate(encapsulated.encapsulation());
        return MessageDigest.isEqual(encapsulated.key().getEncoded(), recovered.getEncoded());
    }

    public static void main(String[] args) throws Exception {
        if (!roundTrip()) throw new IllegalStateException("Shared keys differ");
        System.out.println("KEM round trip passed");
    }
}
"""

SIGNATURE = """import java.nio.charset.StandardCharsets;
import java.security.KeyPairGenerator;
import java.security.Security;
import java.security.Signature;
import org.bouncycastle.jce.provider.BouncyCastleProvider;

class Main {
    static boolean roundTrip() throws Exception {
        var provider = new BouncyCastleProvider();
        Security.addProvider(provider);
        var keys = KeyPairGenerator.getInstance("MECHANISM", provider).generateKeyPair();
        var message = "PQC Arcade example".getBytes(StandardCharsets.UTF_8);
        var signer = Signature.getInstance("MECHANISM", provider);
        signer.initSign(keys.getPrivate());
        signer.update(message);
        var signature = signer.sign();

        var verifier = Signature.getInstance("MECHANISM", provider);
        verifier.initVerify(keys.getPublic());
        verifier.update(message);
        if (!verifier.verify(signature)) return false;

        verifier.initVerify(keys.getPublic());
        verifier.update("Modified message".getBytes(StandardCharsets.UTF_8));
        return !verifier.verify(signature);
    }

    public static void main(String[] args) throws Exception {
        if (!roundTrip()) throw new IllegalStateException("Signature checks failed");
        System.out.println("Signature checks passed");
    }
}
"""

POM = """<project xmlns="http://maven.apache.org/POM/4.0.0">
  <modelVersion>4.0.0</modelVersion>
  <groupId>org.pqcarcade</groupId>
  <artifactId>example</artifactId>
  <version>1.0.0</version>
  <dependencies>
    <dependency>
      <groupId>org.bouncycastle</groupId>
      <artifactId>bcprov-jdk18on</artifactId>
      <version>1.87</version>
    </dependency>
  </dependencies>
</project>
"""


def generate_java(label, mechanism, is_kem):
    return {
        "Main.java": (KEM if is_kem else SIGNATURE).replace("MECHANISM", mechanism),
        "TestMain.java": """class TestMain {
    public static void main(String[] args) throws Exception {
        if (!Main.roundTrip()) throw new AssertionError("Round trip failed");
    }
}
""",
        "pom.xml": POM,
        "README.md": f"""# {label} in Java

Use JDK 21 or newer and Maven. Fetch the pinned provider and run the example.

```sh
mvn org.apache.maven.plugins:maven-dependency-plugin:3.11.0:copy-dependencies
javac -cp 'target/dependency/*' Main.java TestMain.java
java -cp '.:target/dependency/*' Main
java -cp '.:target/dependency/*' TestMain
```

On Windows use a semicolon as the Java classpath separator. Bouncy Castle handles
key generation and crypto operations. Check its algorithm and encoding details for
wire sizes. Authenticate public keys, protect private keys and choose vetted
implementations for deployment. For hybrid TLS, use RFC 10024 support in your stack.
""",
    }
