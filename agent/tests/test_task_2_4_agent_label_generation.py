"""
Test Task 2.4: Agent LABEL Generation

Verifies that:
1. Agent generates files to /challenges/generated/{generation_id}/
2. Dockerfile contains required LABELs (title, difficulty, protocol, category)
3. Dockerfile contains EXPOSE instructions
4. API response includes challenge_path
"""

import json
from pathlib import Path


def test_agent_generates_files_with_labels_and_expose():
    """
    Task 2.4: Test agent file generation
    
    Verifies:
    - Files written to /challenges/generated/{generation_id}/
    - Dockerfile contains required LABELs
    - EXPOSE instructions present
    - API returns challenge_path
    """
    import subprocess
    
    # Generate a sample challenge
    prompt = "Create a simple web challenge with SQL injection vulnerability on port 8080"
    
    result = subprocess.run(
        [
            "curl", "-X", "POST", "http://localhost:8500/api/v1/generate",
            "-H", "Content-Type: application/json",
            "-d", json.dumps({"prompt": prompt})
        ],
        capture_output=True,
        text=True,
        timeout=60
    )
    
    assert result.returncode == 0, f"API call failed: {result.stderr}"
    
    # Parse response
    response = json.loads(result.stdout)
    
    # Verify response structure
    assert "generation_id" in response, "Response missing generation_id"
    assert "challenge_path" in response, "Response missing challenge_path"
    assert "dockerfile" in response, "Response missing dockerfile"
    
    generation_id = response["generation_id"]
    challenge_path = response["challenge_path"]
    dockerfile_content = response["dockerfile"]
    
    # Verify challenge_path format
    assert challenge_path == f"generated/{generation_id}", \
        f"challenge_path should be 'generated/{{generation_id}}', got: {challenge_path}"
    
    # Verify files exist on filesystem (host path)
    base_path = Path("challenges/generated") / generation_id
    assert base_path.exists(), f"Generation directory not found: {base_path}"
    assert (base_path / "Dockerfile").exists(), "Dockerfile not found"
    assert (base_path / "docker-compose.yml").exists(), "docker-compose.yml not found"
    assert (base_path / "entrypoint.sh").exists(), "entrypoint.sh not found"
    
    # Read Dockerfile from filesystem
    dockerfile_from_fs = (base_path / "Dockerfile").read_text()
    
    # Verify required LABELs are present
    required_labels = [
        "challenge.title",
        "challenge.difficulty",
        "challenge.protocol",
        "challenge.category"
    ]
    
    for label in required_labels:
        assert f"LABEL {label}=" in dockerfile_from_fs, \
            f"Required LABEL '{label}' not found in Dockerfile"
    
    # Verify EXPOSE instruction is present
    assert "EXPOSE" in dockerfile_from_fs, "EXPOSE instruction not found in Dockerfile"
    
    # Verify difficulty value is valid
    import re
    difficulty_match = re.search(r'LABEL challenge\.difficulty="?([^"\n]+)"?', dockerfile_from_fs)
    assert difficulty_match, "Could not extract difficulty value"
    difficulty = difficulty_match.group(1).strip('"\'')
    assert difficulty in ["easy", "medium", "hard"], \
        f"Invalid difficulty value: {difficulty}"
    
    # Verify protocol value is valid
    protocol_match = re.search(r'LABEL challenge\.protocol="?([^"\n]+)"?', dockerfile_from_fs)
    assert protocol_match, "Could not extract protocol value"
    protocol = protocol_match.group(1).strip('"\'')
    assert protocol in ["http", "https", "tcp", "udp"], \
        f"Invalid protocol value: {protocol}"
    
    # Verify category value is valid
    category_match = re.search(r'LABEL challenge\.category="?([^"\n]+)"?', dockerfile_from_fs)
    assert category_match, "Could not extract category value"
    category = category_match.group(1).strip('"\'')
    assert category in ["web", "crypto", "pwn", "reverse", "forensics", "misc"], \
        f"Invalid category value: {category}"
    
    # Verify CMD or ENTRYPOINT is present
    assert "CMD" in dockerfile_from_fs or "ENTRYPOINT" in dockerfile_from_fs, \
        "Dockerfile must contain CMD or ENTRYPOINT instruction"
    
    print(f"✓ Task 2.4 verification passed for generation_id: {generation_id}")
    print(f"✓ Files written to: {base_path}")
    print(f"✓ challenge_path: {challenge_path}")
    print(f"✓ All required LABELs present")
    print(f"✓ EXPOSE instruction present")
    print(f"✓ Difficulty: {difficulty}")
    print(f"✓ Protocol: {protocol}")
    print(f"✓ Category: {category}")


if __name__ == "__main__":
    test_agent_generates_files_with_labels_and_expose()
