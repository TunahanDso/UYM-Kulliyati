#include <stdint.h>
volatile uint32_t calibration_tag = UINT32_C(0x12345678);
volatile uint32_t boot_observation;
volatile uint32_t reset_record __attribute__((section(".noinit")));
volatile uint8_t dma_buffer[1024] __attribute__((section(".dma"), aligned(32)));
void app_main(void)
{
    boot_observation = calibration_tag;
    for (unsigned i = 0; i < sizeof dma_buffer; ++i)
        dma_buffer[i] = 0;
    for (;;) { __asm__ volatile ("nop"); }
}
