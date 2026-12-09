// UYM-009 ch08: combined operation contract, not a hardware driver.
using System;
using System.Threading;
using System.Threading.Tasks;
public interface II2cCombined {
    // Implementation must hold bus ownership across repeated START and honor cancellation.
    ValueTask WriteReadAsync(byte address7, ReadOnlyMemory<byte> write,
        Memory<byte> read, CancellationToken cancellation);
}
public static class SensorRead {
    public static ValueTask ReadRegisterAsync(II2cCombined bus, byte address7,
        byte register, Memory<byte> result, CancellationToken cancellation) {
        if (address7 < 8 || address7 > 0x77 || result.IsEmpty)
            throw new ArgumentOutOfRangeException();
        return bus.WriteReadAsync(address7, new byte[]{register}, result, cancellation);
    }
}
