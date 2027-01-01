#include <iostream>
#include <algorithm>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    int a[3];
    std::cin >> a[0] >> a[1] >> a[2];
    std::sort(a, a + 3);
    long long lhs = 1LL * a[0] * a[0] + 1LL * a[1] * a[1];
    long long rhs = 1LL * a[2] * a[2];
    std::cout << (lhs == rhs ? "YES" : "NO") << '\n';

    return 0;
}
