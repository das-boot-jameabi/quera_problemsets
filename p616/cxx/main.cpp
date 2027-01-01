#include <iostream>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    long long n;
    std::cin >> n;
    long long p = 1;
    while (p <= n) p *= 2;
    std::cout << p << "\n";

    return 0;
}
