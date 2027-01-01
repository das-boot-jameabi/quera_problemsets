#include <iostream>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    int a, b, c;
    std::cin >> a >> b >> c;

    if (a > 0 && b > 0 && c > 0 && a + b + c == 180)
        std::cout << "Yes\n";
    else
        std::cout << "No\n";

    return 0;
}
