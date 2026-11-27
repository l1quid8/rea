__attribute__((noinline)) int rea_probe(int x) { return x * 7 + 3; }
int main(void) { return rea_probe(5); }
