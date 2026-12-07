"""Example: invoke one operator-allowlisted external n8n workflow."""
from sovereign_n8n import N8nConfig, WorkflowContract, WorkflowRegistry


def main() -> None:
    registry = WorkflowRegistry.from_contracts([
        WorkflowContract(
            workflow_id="customer-intake",
            webhook_path="webhook/customer-intake",
            required_input_fields=("customer_id", "request"),
            required_output_fields=("accepted",),
        )
    ])
    client = N8nConfig.from_env().create_client(registry=registry)
    result = client.execute_workflow(
        "customer-intake",
        {"customer_id": "example-customer", "request": "Request a callback"},
        idempotency_key="example-request-0001",
    )
    print(result)


if __name__ == "__main__":
    main()
