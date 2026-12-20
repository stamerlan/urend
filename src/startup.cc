#include <cstdint>

extern "C" {
extern std::uint32_t _sidata[], _sdata[], _edata[], _sbss[], _ebss[];
extern void (*__init_array_start[])();
extern void (*__init_array_end[])();
}

void main(void);

extern "C" [[noreturn]] void reset(void)
{
	/* enable full access to the FPU (CP10, CP11) before any FP code runs */
	*reinterpret_cast<volatile std::uint32_t *>(0xE000ED88) |= 0xFu << 20;
	asm volatile("dsb\n\tisb");

	std::uint32_t *src = _sidata;
	for (std::uint32_t *dst = _sdata; dst < _edata;)
		*dst++ = *src++;
	for (std::uint32_t *dst = _sbss; dst < _ebss;)
		*dst++ = 0;
	for (auto *ctor = __init_array_start; ctor < __init_array_end; ctor++)
		(*ctor)();

	main();
	for (;;);
}

[[noreturn]] static void nohandler(void)
{
	for (;;);
}

/* stack pointer goes right before this table, see stm32f429.ld */
[[gnu::section(".isr_vector"), gnu::used]]
static void(*const vectors[15])(void) = {
	reset,
	nohandler, /* NMI */
	nohandler, /* HardFault */
	nohandler, /* MemManage */
	nohandler, /* BusFault */
	nohandler, /* UsageFault */
	nullptr,
	nullptr,
	nullptr,
	nullptr,
	nohandler, /* SVCall */
	nohandler, /* DebugMonitor */
	nullptr,
	nohandler, /* PendSV */
	nohandler, /* SysTick */
};
