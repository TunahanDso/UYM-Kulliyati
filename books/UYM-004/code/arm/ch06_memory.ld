ENTRY(Reset_Handler)
MEMORY {
  FLASH (rx) : ORIGIN = 0x08008000, LENGTH = 192K
  RAM (rwx)  : ORIGIN = 0x20000000, LENGTH = 128K
}
__stack_top = ORIGIN(RAM) + LENGTH(RAM);
__stack_bottom = __stack_top - 16K;
PHDRS {
  flash PT_LOAD FLAGS(5);
  data PT_LOAD FLAGS(6);
  ram PT_LOAD FLAGS(6);
}
SECTIONS {
  .isr_vector ORIGIN(FLASH) : { KEEP(*(.isr_vector)) } > FLASH :flash
  .text : { *(.text*) *(.rodata*) } > FLASH :flash
  .ARM.exidx : { *(.ARM.exidx*) } > FLASH :flash
  .data : ALIGN(4) {
    __data_start = .; *(.data*) __data_end = .;
  } > RAM AT> FLASH :data
  __data_load = LOADADDR(.data);
  .bss (NOLOAD) : ALIGN(4) {
    __bss_start = .; *(.bss*) *(COMMON) __bss_end = .;
  } > RAM :ram
  .noinit (NOLOAD) : ALIGN(4) { *(.noinit*) } > RAM :ram
  .dma (NOLOAD) : ALIGN(32) { *(.dma*) } > RAM :ram
  __ram_used_end = .;
  ASSERT(__ram_used_end <= __stack_bottom, "RAM/stack overlap")
  ASSERT((ADDR(.isr_vector) & 255) == 0, "vector alignment")
  ASSERT(LOADADDR(.data) + SIZEOF(.data) <= ORIGIN(FLASH) + LENGTH(FLASH), "flash overflow")
}
