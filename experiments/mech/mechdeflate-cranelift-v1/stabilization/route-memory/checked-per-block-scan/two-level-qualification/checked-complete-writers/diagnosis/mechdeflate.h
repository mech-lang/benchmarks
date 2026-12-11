#include "mechdeflate_level6.h"
#define mechdeflate_context_v1 mechdeflate_level6_context_v1
#define mechdeflate_loan_v1 mechdeflate_level6_loan_v1
#define mechdeflate_status_v1 mechdeflate_level6_status_v1
#define mechdeflate_result_v1 mechdeflate_level6_result_v1
#define MECHDEFLATE_OK MECHDEFLATE_LEVEL6_OK
#define mechdeflate_context_destroy_v1 mechdeflate_level6_context_destroy_v1
#define mechdeflate_result_init_v1 mechdeflate_level6_result_init_v1
#define mechdeflate_result_release_v1 mechdeflate_level6_result_release_v1
#define mechdeflate_result_view_v1 mechdeflate_level6_result_view_v1
#define mechdeflate_invoke_v1 mechdeflate_level6_invoke_v1
static inline mechdeflate_status_v1 mechdeflate_context_create_level_v1(uint32_t level,uint64_t work,uint64_t heap,uint64_t stack,mechdeflate_context_v1 **ctx){
    if (level!=6) return (mechdeflate_status_v1){1,0,0};
    return mechdeflate_level6_context_create_v1(work,heap,stack,ctx);
}
