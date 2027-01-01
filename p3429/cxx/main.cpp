#include <iostream>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    int t;
    std::cin >> t;

    if (t > 100)
        std::cout << "Steam\n";
    else if (t < 0)
        std::cout << "Ice\n";
    else
        std::cout << "Water\n";

    return 0;
}
