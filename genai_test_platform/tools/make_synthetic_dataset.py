"""
Synthetic Dataset Generator - Creates fake PRDs, OpenAPI specs, compliance rules, and logs
"""
import json
import random
from pathlib import Path
from faker import Faker
from datetime import datetime, timedelta

fake = Faker()


def generate_openapi_spec():
    """Generate a synthetic OpenAPI specification"""
    
    spec = {
        "openapi": "3.0.0",
        "info": {
            "title": "Financial Services API",
            "description": "API for managing financial transactions, accounts, and users",
            "version": "1.0.0",
            "contact": {
                "name": "API Support",
                "email": "api@example.com"
            }
        },
        "servers": [
            {
                "url": "https://api.example.com/v1",
                "description": "Production server"
            },
            {
                "url": "http://localhost:9000/api/v1",
                "description": "Development server"
            }
        ],
        "paths": {
            "/health": {
                "get": {
                    "summary": "Health check",
                    "description": "Check if the API is running",
                    "responses": {
                        "200": {
                            "description": "API is healthy",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "status": {"type": "string"},
                                            "timestamp": {"type": "string"}
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            },
            "/users": {
                "get": {
                    "summary": "List users",
                    "description": "Get a list of all users",
                    "security": [{"bearerAuth": []}],
                    "responses": {
                        "200": {
                            "description": "List of users",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "users": {
                                                "type": "array",
                                                "items": {"$ref": "#/components/schemas/User"}
                                            }
                                        }
                                    }
                                }
                            }
                        },
                        "401": {"description": "Unauthorized"}
                    }
                },
                "post": {
                    "summary": "Create user",
                    "description": "Create a new user account",
                    "security": [{"bearerAuth": []}],
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/UserCreate"}
                            }
                        }
                    },
                    "responses": {
                        "201": {
                            "description": "User created",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/User"}
                                }
                            }
                        },
                        "400": {"description": "Invalid input"},
                        "401": {"description": "Unauthorized"},
                        "409": {"description": "User already exists"}
                    }
                }
            },
            "/users/{userId}": {
                "get": {
                    "summary": "Get user",
                    "description": "Get user by ID",
                    "security": [{"bearerAuth": []}],
                    "parameters": [
                        {
                            "name": "userId",
                            "in": "path",
                            "required": True,
                            "schema": {"type": "string"}
                        }
                    ],
                    "responses": {
                        "200": {
                            "description": "User details",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/User"}
                                }
                            }
                        },
                        "401": {"description": "Unauthorized"},
                        "404": {"description": "User not found"}
                    }
                }
            },
            "/transfers": {
                "get": {
                    "summary": "List transfers",
                    "description": "Get a list of all transfers",
                    "security": [{"bearerAuth": []}],
                    "responses": {
                        "200": {
                            "description": "List of transfers",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "transfers": {
                                                "type": "array",
                                                "items": {"$ref": "#/components/schemas/Transfer"}
                                            }
                                        }
                                    }
                                }
                            }
                        },
                        "401": {"description": "Unauthorized"}
                    }
                },
                "post": {
                    "summary": "Create transfer",
                    "description": "Create a new transfer between accounts",
                    "security": [{"bearerAuth": []}],
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/TransferCreate"}
                            }
                        }
                    },
                    "responses": {
                        "201": {
                            "description": "Transfer created",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/Transfer"}
                                }
                            }
                        },
                        "400": {"description": "Invalid input or insufficient balance"},
                        "401": {"description": "Unauthorized"},
                        "404": {"description": "Account not found"}
                    }
                }
            },
            "/accounts": {
                "get": {
                    "summary": "List accounts",
                    "description": "Get a list of all accounts",
                    "security": [{"bearerAuth": []}],
                    "responses": {
                        "200": {
                            "description": "List of accounts",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "accounts": {
                                                "type": "array",
                                                "items": {"$ref": "#/components/schemas/Account"}
                                            }
                                        }
                                    }
                                }
                            }
                        },
                        "401": {"description": "Unauthorized"}
                    }
                }
            },
            "/accounts/{accountId}/balance": {
                "get": {
                    "summary": "Get account balance",
                    "description": "Get the current balance of an account",
                    "security": [{"bearerAuth": []}],
                    "parameters": [
                        {
                            "name": "accountId",
                            "in": "path",
                            "required": True,
                            "schema": {"type": "string"}
                        }
                    ],
                    "responses": {
                        "200": {
                            "description": "Account balance",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "account_id": {"type": "string"},
                                            "balance": {"type": "number"},
                                            "timestamp": {"type": "string"}
                                        }
                                    }
                                }
                            }
                        },
                        "401": {"description": "Unauthorized"},
                        "404": {"description": "Account not found"}
                    }
                }
            }
        },
        "components": {
            "schemas": {
                "User": {
                    "type": "object",
                    "properties": {
                        "id": {"type": "string"},
                        "username": {"type": "string"},
                        "email": {"type": "string", "format": "email"},
                        "full_name": {"type": "string"},
                        "created_at": {"type": "string", "format": "date-time"}
                    },
                    "required": ["id", "username", "email"]
                },
                "UserCreate": {
                    "type": "object",
                    "properties": {
                        "username": {"type": "string"},
                        "email": {"type": "string", "format": "email"},
                        "full_name": {"type": "string"}
                    },
                    "required": ["username", "email"]
                },
                "Transfer": {
                    "type": "object",
                    "properties": {
                        "id": {"type": "string"},
                        "from_account": {"type": "string"},
                        "to_account": {"type": "string"},
                        "amount": {"type": "number"},
                        "status": {"type": "string", "enum": ["PENDING", "COMPLETED", "FAILED"]},
                        "created_at": {"type": "string", "format": "date-time"}
                    },
                    "required": ["id", "from_account", "to_account", "amount", "status"]
                },
                "TransferCreate": {
                    "type": "object",
                    "properties": {
                        "from_account": {"type": "string"},
                        "to_account": {"type": "string"},
                        "amount": {"type": "number", "minimum": 0.01}
                    },
                    "required": ["from_account", "to_account", "amount"]
                },
                "Account": {
                    "type": "object",
                    "properties": {
                        "id": {"type": "string"},
                        "balance": {"type": "number"},
                        "owner": {"type": "string"}
                    },
                    "required": ["id", "balance", "owner"]
                }
            },
            "securitySchemes": {
                "bearerAuth": {
                    "type": "http",
                    "scheme": "bearer",
                    "bearerFormat": "JWT"
                }
            }
        }
    }
    
    return spec


def generate_prd():
    """Generate a synthetic PRD document"""
    
    prd = f"""# Product Requirements Document: Financial Services Platform


**Product Name**: Financial Services Platform API
**Version**: 1.0.0
**Date**: {datetime.now().strftime('%Y-%m-%d')}
**Author**: {fake.name()}


The Financial Services Platform provides a comprehensive API for managing user accounts, financial transfers, and account balances. The system is designed to be secure, scalable, and compliant with financial regulations.


- Provide secure user authentication and authorization
- Enable seamless money transfers between accounts
- Maintain accurate account balances
- Ensure compliance with financial regulations
- Provide audit trails for all transactions



- Users must be able to create accounts with unique usernames
- Email addresses must be validated and unique
- User authentication must use JWT tokens
- Users must be able to update their profile information
- Admin users can view and manage all user accounts


- Transfers must validate source and destination accounts exist
- Transfers must check for sufficient balance before processing
- Transfer amounts must be positive numbers
- All transfers must be logged with timestamps
- Failed transfers must provide clear error messages
- Transfer status must be tracked (PENDING, COMPLETED, FAILED)


- Each account must have a unique identifier
- Account balances must be accurate and updated in real-time
- Balance inquiries must be authenticated
- Negative balances are not allowed
- Account history must be maintained



- All endpoints (except health check) require authentication
- JWT tokens must expire after 1 hour
- Passwords must be hashed using bcrypt
- API must use HTTPS in production
- Rate limiting must be implemented to prevent abuse


- API response time must be < 200ms for 95% of requests
- System must handle 1000 concurrent users
- Database queries must be optimized
- Caching should be used where appropriate


- All transactions must be logged for audit purposes
- System must comply with PCI DSS standards
- Data retention policy: 7 years for transaction records
- User data must be encrypted at rest
- GDPR compliance for user data handling


- GET /api/v1/health - No authentication required

- GET /api/v1/users - List all users (admin only)
- POST /api/v1/users - Create new user
- GET /api/v1/users/{{userId}} - Get user details
- PUT /api/v1/users/{{userId}} - Update user
- DELETE /api/v1/users/{{userId}} - Delete user

- GET /api/v1/transfers - List all transfers
- POST /api/v1/transfers - Create new transfer
- GET /api/v1/transfers/{{transferId}} - Get transfer details

- GET /api/v1/accounts - List all accounts
- GET /api/v1/accounts/{{accountId}} - Get account details
- GET /api/v1/accounts/{{accountId}}/balance - Get account balance


- 400 Bad Request - Invalid input data
- 401 Unauthorized - Missing or invalid authentication
- 403 Forbidden - Insufficient permissions
- 404 Not Found - Resource not found
- 409 Conflict - Resource already exists
- 500 Internal Server Error - Server error


- Unit tests for all business logic
- Integration tests for all API endpoints
- Load testing for performance validation
- Security testing for vulnerability assessment
- Contract testing against OpenAPI specification


- All API endpoints return correct status codes
- Transfer validation prevents invalid transactions
- Authentication works correctly for all protected endpoints
- System maintains data consistency
- Performance targets are met
- All compliance requirements are satisfied


- System will use PostgreSQL database
- JWT tokens for authentication
- RESTful API design principles
- JSON for request/response format
- Microservices architecture for scalability
"""
    
    return prd


def generate_compliance_rules():
    """Generate synthetic compliance rules"""
    
    rules = {
        "compliance_rules": [
            {
                "id": "RULE-001",
                "category": "Authentication",
                "rule": "All endpoints except health check must require authentication",
                "severity": "Critical",
                "validation": "Check that 401 is returned for unauthenticated requests"
            },
            {
                "id": "RULE-002",
                "category": "Data Validation",
                "rule": "Email addresses must be validated and unique",
                "severity": "High",
                "validation": "Verify email format validation and uniqueness constraint"
            },
            {
                "id": "RULE-003",
                "category": "Financial",
                "rule": "Transfer amounts must be positive",
                "severity": "Critical",
                "validation": "Test that negative or zero amounts are rejected"
            },
            {
                "id": "RULE-004",
                "category": "Financial",
                "rule": "Transfers must validate sufficient balance",
                "severity": "Critical",
                "validation": "Test that transfers exceeding balance are rejected"
            },
            {
                "id": "RULE-005",
                "category": "Financial",
                "rule": "Account balances cannot be negative",
                "severity": "Critical",
                "validation": "Verify balance constraints are enforced"
            },
            {
                "id": "RULE-006",
                "category": "Audit",
                "rule": "All transactions must be logged with timestamps",
                "severity": "High",
                "validation": "Check that transaction logs include timestamps"
            },
            {
                "id": "RULE-007",
                "category": "Error Handling",
                "rule": "Failed operations must return appropriate error codes",
                "severity": "Medium",
                "validation": "Verify correct HTTP status codes for error scenarios"
            },
            {
                "id": "RULE-008",
                "category": "Data Integrity",
                "rule": "Account IDs must be unique and immutable",
                "severity": "Critical",
                "validation": "Test that duplicate account IDs are prevented"
            }
        ]
    }
    
    return rules


def generate_ci_logs():
    """Generate synthetic CI/CD logs"""
    
    logs = []
    
    for i in range(10):
        date = datetime.now() - timedelta(days=i)
        status = random.choice(["success", "success", "success", "failure"])
        
        log = {
            "run_id": f"RUN-{1000 + i}",
            "workflow": "CI/CD Pipeline",
            "status": status,
            "started_at": date.isoformat(),
            "completed_at": (date + timedelta(minutes=random.randint(5, 30))).isoformat(),
            "duration_seconds": random.randint(300, 1800),
            "jobs": [
                {
                    "name": "lint",
                    "status": "success" if status == "success" else random.choice(["success", "failure"]),
                    "duration": random.randint(30, 120)
                },
                {
                    "name": "test",
                    "status": status,
                    "duration": random.randint(120, 600),
                    "tests_passed": random.randint(50, 100) if status == "success" else random.randint(30, 70),
                    "tests_failed": 0 if status == "success" else random.randint(1, 20)
                },
                {
                    "name": "build",
                    "status": "success" if status == "success" else random.choice(["success", "failure"]),
                    "duration": random.randint(60, 300)
                }
            ]
        }
        
        logs.append(log)
    
    return {"ci_logs": logs}


def generate_test_examples():
    """Generate example test cases"""
    
    tests = {
        "example_tests": [
            {
                "file": "test_users.py",
                "content": """import pytest
import requests

def test_create_user_success():
    response = requests.post('/api/v1/users', json={
        'username': 'testuser',
        'email': 'test@example.com'
    })
    assert response.status_code == 201
    assert 'id' in response.json()

def test_create_user_duplicate_username():
    requests.post('/api/v1/users', json={
        'username': 'duplicate',
        'email': 'user1@example.com'
    })
    
    response = requests.post('/api/v1/users', json={
        'username': 'duplicate',
        'email': 'user2@example.com'
    })
    assert response.status_code == 409
"""
            },
            {
                "file": "test_transfers.py",
                "content": """import pytest
import requests

def test_transfer_success():
    response = requests.post('/api/v1/transfers', json={
        'from_account': 'ACC001',
        'to_account': 'ACC002',
        'amount': 100.00
    })
    assert response.status_code == 201
    assert response.json()['status'] == 'COMPLETED'

def test_transfer_insufficient_balance():
    response = requests.post('/api/v1/transfers', json={
        'from_account': 'ACC001',
        'to_account': 'ACC002',
        'amount': 999999.00
    })
    assert response.status_code == 400
    assert 'insufficient' in response.json()['detail'].lower()
"""
            }
        ]
    }
    
    return tests


def main():
    """Generate all synthetic datasets"""
    
    output_dir = Path("storage/synthetic_data")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print("Generating synthetic datasets...")
    
    openapi_spec = generate_openapi_spec()
    with open(output_dir / "synthetic_openapi.json", "w") as f:
        json.dump(openapi_spec, f, indent=2)
    print("✓ Generated OpenAPI specification")
    
    prd = generate_prd()
    with open(output_dir / "synthetic_prd.md", "w") as f:
        f.write(prd)
    print("✓ Generated PRD document")
    
    rules = generate_compliance_rules()
    with open(output_dir / "compliance_rules.json", "w") as f:
        json.dump(rules, f, indent=2)
    print("✓ Generated compliance rules")
    
    logs = generate_ci_logs()
    with open(output_dir / "ci_logs.json", "w") as f:
        json.dump(logs, f, indent=2)
    print("✓ Generated CI/CD logs")
    
    tests = generate_test_examples()
    with open(output_dir / "test_examples.json", "w") as f:
        json.dump(tests, f, indent=2)
    print("✓ Generated test examples")
    
    print(f"\n✅ All synthetic datasets generated in {output_dir}")
    print("\nYou can now use these files for offline testing:")
    print("- synthetic_openapi.json: Upload as OpenAPI spec")
    print("- synthetic_prd.md: Upload as PRD document")
    print("- compliance_rules.json: Reference for validation rules")
    print("- ci_logs.json: Historical CI/CD data")
    print("- test_examples.json: Example test cases")


if __name__ == "__main__":
    main()
