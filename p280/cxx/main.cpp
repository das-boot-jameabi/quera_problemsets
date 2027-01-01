#include <iostream>
#include <algorithm>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    int a[3];
    std::cin >> a[0] >> a[1] >> a[2];

    int c = std::max(a[0], std::max(a[1], a[2]));
    long long sumSq = 1LL * a[0] * a[0] + 1LL * a[1] * a[1] + 1LL * a[2] * a[2];
    long long rhs = 1LL * c * c;
    std::cout << (sumSq - rhs == rhs ? "YES" : "NO") << '\n';
    return 0;
}
