// Educational stream reader. Consumer must copy if it retains the chunk.
using System;
using System.IO;
using System.Threading;
using System.Threading.Tasks;
public static class SerialChunks {
    public static async Task ReadAsync(Stream stream, Action<ReadOnlyMemory<byte>> consume,
        CancellationToken cancellation) {
        byte[] buffer = new byte[256];
        while (true) {
            int n = await stream.ReadAsync(buffer.AsMemory(), cancellation).ConfigureAwait(false);
            if (n == 0) return;
            consume(buffer.AsMemory(0,n));
        }
    }
}
