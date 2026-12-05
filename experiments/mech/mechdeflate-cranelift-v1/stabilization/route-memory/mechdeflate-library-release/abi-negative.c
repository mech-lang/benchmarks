#include "mechdeflate.h"
#include <assert.h>
#include <stdio.h>

int main(void) {
  mechdeflate_context_v1 *context = (mechdeflate_context_v1 *)(uintptr_t)1;
  mechdeflate_status_v1 status = mechdeflate_context_create_v1(1, 1, 1, &context);
  assert(status.class_code == MECHDEFLATE_BINDING);
  assert(status.native_status == 0 && status.native_origin == 0);
  assert(context == NULL);
  puts("Versioned module with a different runtime fingerprint rejected before binding");
  return 0;
}
