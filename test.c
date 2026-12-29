#include <stdio.h>

int sum = 0;
int i, j;
int nums[2][3] = { {1, 2, 3}, {4, 5, 6} };
char label[] = "Total";
    float avg = 0.0;


void calculateSum() {
    for(i = 0; i < 2; i++) {
        for(j = 0; j < 3; j++) {
            sum = sum + nums[i][j];
        }
    }
}

int main() {
    calculateSum();  
    avg = sum / 6.0;
    printf("%s Sum: %d, Average: %.2f\n", label, sum, avg);
    return 0;
}