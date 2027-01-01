#include <iostream>
#include <string>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    std::string n;
    std::cin >> n;

    long long sum = 0;
    for (char c : n) sum += c - '0';

    while (sum >= 10) {
        long long next = 0;
        while (sum > 0) {
            next += sum % 10;
            sum /= 10;
        }
        sum = next;
    }

    std::cout << sum << '\n';
    return 0;
}
