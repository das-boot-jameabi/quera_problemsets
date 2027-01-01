#include <iostream>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    int n;
    std::cin >> n;

    std::cout << "W";
    for (int i = 0; i < n; ++i)
        std::cout << "o";
    std::cout << "w!\n";

    return 0;
}
