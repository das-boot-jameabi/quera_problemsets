package main

import (
	"bufio"
	"fmt"
	"os"
)

func main() {
	in := bufio.NewScanner(os.Stdin)
	out := bufio.NewWriter(os.Stdout)
	defer out.Flush()

	_ = in

	// TODO: پیاده‌سازی راه‌حل
	fmt.Print()
}
