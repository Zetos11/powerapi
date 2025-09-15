# Copyright (c) 2025, Inria
# Copyright (c) 2025, University of Lille
# All rights reserved.
#
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions are met:
#
# * Redistributions of source code must retain the above copyright notice, this
#   list of conditions and the following disclaimer.
#
# * Redistributions in binary form must reproduce the above copyright notice,
#   this list of conditions and the following disclaimer in the documentation
#   and/or other materials provided with the distribution.
#
# * Neither the name of the copyright holder nor the names of its
#   contributors may be used to endorse or promote products derived from
#   this software without specific prior written permission.
#
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
# AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
# IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
# DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE
# FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL
# DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR
# SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
# CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY,
# OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
# OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
from abc import ABC
from typing import Iterable

from powerapi.database.exceptions import WriteFailed
from powerapi.database.driver import WritableDatabase
from report import power_report


class TerminalOutput(WritableDatabase, ABC):
    """
    Terminal output database driver.
    Allow to show reports in terminal.
    """
    def write(self, reports: Iterable[power_report]) -> None:
        """
        Write a summary of the reports in the console.
        :param reports: Iterable of reports
        :raise: WriteFailed if the operation fails
        """
        data = {}
        try:
            for report in reports:
                if not report.target in data and not report.metadata.get('ratio') == 1.0:
                    data[report.target] = []
                if not report.metadata.get('ratio') == 1.0:
                    data[report.target].append(report.power)

            #print(f'Power estimation ranking per target:')

            for target in data:
                data[target] = sum(data[target]) / len(data[target])

            data_order = {k: v for k, v in sorted(data.items(), key=lambda item: item[1], reverse=True)}

            for target in data_order:
                print(f' - {target}: {data_order[target]}')



        except OSError as exn:
            raise WriteFailed(f'Failed to write reports to the console: {exn}') from exn