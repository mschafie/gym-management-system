#include <stdio.h>
#include <stdlib.h>

int main(int argc, char *argv[]) {
    // 1. Validation
    if (argc != 3) {
        printf("Error: Usage -> ./calculate_change <total_fee> <amount_paid>\n");
        return 1;
    }

    // 2. Parse arguments
    double total_fee = atof(argv[1]);
    double amount_paid = atof(argv[2]);

    // 3. Logic: Check for insufficient funds
    if (amount_paid < total_fee) {
        printf("Transaction Failed: Insufficient funds. Short by $%.2f\n", total_fee - amount_paid);
        return 1; // Error code
    }

    // 4. Logic: Calculate Change
    double change = amount_paid - total_fee;

    // 5. Output
    printf("Payment Successful! Change to return: $%.2f\n", change);

    return 0; // Success
}