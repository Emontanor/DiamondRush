__attribute__((visibility("hidden"))) int alg1_solve(const int* cells, int H, char* out_moves, int out_capacity,
                                                    int* out_is_final);
__attribute__((visibility("hidden"))) int alg2_solve(const int* cells, int H, char* out_moves, int out_capacity,
                                                    int* out_is_final);
__attribute__((visibility("hidden"))) int alg3_solve(const int* cells, int H, char* out_moves, int out_capacity,
                                                    int* out_is_final);

extern "C" __attribute__((visibility("default")))
int dr_solve_v1(const int* cells, int n, int algorithm, char* out_moves, int out_capacity, int* out_is_final) {
    if (n & 7) return -1;
    const int H = n >> 3;
    if (H < 1 || H > 16 || algorithm < 1 || algorithm > 3) return -1;

    int np = 0;
    for (int i = 0; i < n; i++) {
        const unsigned v = static_cast<unsigned>(cells[i]);
        if (v > 19) return -1;
        np += (v == 10) | (v == 17) | (v == 18);
    }
    if (np != 1) return -1;

    switch (algorithm) {
        case 1: return alg1_solve(cells, H, out_moves, out_capacity, out_is_final);
        case 2: return alg2_solve(cells, H, out_moves, out_capacity, out_is_final);
        case 3: return alg3_solve(cells, H, out_moves, out_capacity, out_is_final);
        default: return -1;
    }
}
